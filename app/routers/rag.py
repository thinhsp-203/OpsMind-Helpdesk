from __future__ import annotations

import logging
import re

from fastapi import APIRouter, HTTPException, Request

from app import store
from app.assistant_policy import diagnose, incident_triage, observation_reference, snapshot
from app.dependencies import current_user
from app.rag import (
    KnowledgeBaseUnavailableError,
    contextualize_question,
    generate_answer,
    is_out_of_scope,
    matches_oos_pattern,
    retrieve_relevant_context,
)
from app.schemas import RAGFeedback, RAGQuestion

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/rag", tags=["rag"])


def _symptom_reference(question, incident):
    source = observation_reference(question, incident)
    if not source:
        return None
    # A second published printer guide can outrank the structured runbook.
    # Keep the original BM25 rank distinct from the displayed card position.
    matches = retrieve_relevant_context(question, top_k=3 if incident == "printer" else 1)
    for rank, match in enumerate(matches, start=1):
        if match["source"] == source:
            break
    else:
        return None
    # Publish only the symptom section. Do not expose repair instructions or
    # imply that connection type, scope or physical link have been verified.
    section = re.search(r"(?ms)^## Triệu chứng[^\n]*\n(.+?)(?=^## |\Z)", match["content"])
    if not section or not section[1].strip():
        return None
    excerpt = section[1].strip()
    hint = (
        "Đèn xanh chưa cho biết máy in nối USB hay qua mạng. Khi gửi IT, ghi lại loại kết nối, số máy bị ảnh hưởng và mã lỗi trên bảng điều khiển nếu có."
        if incident == "printer" else
        "Ghi lại trạng thái đèn cổng LAN và phạm vi ảnh hưởng để gửi IT. Biểu tượng mạng chưa xác định được lỗi cáp."
    )
    return {
        "answer": "Tài liệu dưới đây mô tả dấu hiệu tương tự. " + hint,
        "matches": [dict(match, content=excerpt, matched_excerpt=excerpt, retrieval_rank=rank)],
        "sources": [{key: match[key] for key in ("source", "title", "score")}],
        "grounded": True, "has_sources": True, "answer_verification": "not_verified",
        "llm_generated": False, "context_used": False, "state": "KB_GROUNDED",
        "reference_only": True, "incident_topic": incident,
        "triage": incident_triage({"topic": incident, "state": "HANDOFF_PREVIEW", "facts": {}, "initial_question": question}),
    }


@router.post("/ask")
def ask_rag(request: Request, payload: RAGQuestion) -> dict:
    """Answer with published sources and optional bounded follow-up context.

    `has_sources` (legacy alias `grounded`) describes retrieval only.
    `answer_verification=not_verified` makes no semantic truth/faithfulness claim.
    `context_used` is true only when a recent user description was incorporated.
    """
    user = current_user(request)
    messages = []
    if payload.session_id:
        session = store.get_chat_session(user["username"], payload.session_id)
        if session is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy phiên hội thoại.")
        messages = session["messages"]

    # Khôi phục bước lấy context từ store để tránh lỗi NameError
    context = (
        store.get_incident_context(user["username"], payload.session_id)
        if payload.session_id
        else None
    )
    clear_stale_context = False
    user_messages = [m for m in messages if m["role"] == "user"]
    if context is None and len(user_messages) == 1:
        seed = diagnose(user_messages[0]["content"])
        if seed and seed.get("state") != "IN_SCOPE_NO_SOURCE":
            context = seed["context"]

    if (
        context is not None
        and context.get("state") == "IN_SCOPE_NO_SOURCE"
        and not context.get("pending")
        and not payload.action
        and not payload.fact_answers
        and not payload.step_results
    ):
        context = None
        clear_stale_context = True

    if payload.action or payload.fact_answers or payload.step_results:
        if context is None or (
            payload.expected_revision is not None
            and payload.expected_revision != context.get("revision", 0)
        ):
            raise HTTPException(
                status_code=409,
                detail="Sự cố đã thay đổi. Tải lại lượt hiện tại trước khi xác nhận.",
            )

    expected_revision = context.get("revision", 0) if context else None
    question = payload.question.strip()

    try:
        policy = diagnose(
            question,
            context=context,
            action=payload.action,
            answers=payload.fact_answers,
            step_results=payload.step_results,
            role=user.get("role", "user"),
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    if policy is None and (payload.action or payload.fact_answers or payload.step_results):
        raise HTTPException(
            status_code=422,
            detail="Không có sự cố đang hoạt động cho thao tác này.",
        )

    contextual_question = contextualize_question(question, messages)
    is_explicit_oos = matches_oos_pattern(question) and is_out_of_scope(question)

    try:
        reference = None
        if (not messages and context is None and not is_explicit_oos and policy
                and policy.get("state") == "CLARIFY" and not policy.get("safety_stop")
                and not policy.get("pending_topic")):
            reference = _symptom_reference(question, policy["incident_topic"])
        if reference:
            result = reference
            policy = None
        elif policy and policy.get("incident_topic") != "other_it" and not is_explicit_oos:
            result = {
                "answer": "",
                "sources": [],
                "grounded": False,
                "has_sources": False,
                "answer_verification": "not_verified",
                "context_used": contextual_question != question,
                "triage": {
                    "category": {
                        "printer": "hardware",
                        "paper_jam": "hardware",
                        "network": "network",
                    }.get(policy["incident_topic"], "general"),
                    "priority": "medium",
                    "priority_reason": "Mức tạm thời; cần xác nhận tác động và độ khẩn cấp.",
                },
            }
        else:
            result = generate_answer(contextual_question)
            result["context_used"] = contextual_question != question
    except KnowledgeBaseUnavailableError as exc:
        raise HTTPException(
            status_code=503,
            detail="Kho tri thức tạm thời không khả dụng. Vui lòng thử lại sau.",
        ) from exc

    if policy is None and not is_explicit_oos and not result.get("out_of_scope"):
        if result.get("matches"):
            result["out_of_scope"] = False
            result.setdefault("state", "KB_GROUNDED")
        else:
            policy = diagnose(
                question,
                {
                    "topic": "other_it",
                    "initial_question": question,
                    "facts": {},
                    "state": "CLARIFY",
                    "steps": [],
                    "sources": [],
                },
            )

    if is_explicit_oos:
        result.setdefault("triage", {})["resolution_scope"] = "OUT_OF_SCOPE"
        result["out_of_scope"] = True
        policy = None
    elif policy is None and result.get("out_of_scope"):
        result.setdefault("triage", {})["resolution_scope"] = "OUT_OF_SCOPE"
        result["out_of_scope"] = True

    if policy:
        kb_fallback_needed = bool(policy.pop("kb_fallback_needed", False))
        result.update({k: v for k, v in policy.items() if k != "context"})
        result["out_of_scope"] = False
        context = policy.get("context", {})
        context["revision"] = (expected_revision or 0) + 1
        result["revision"] = context["revision"]

        handoff = policy.get("handoff")
        if isinstance(handoff, dict):
            clean_title = handoff.get("title")
            if clean_title:
                result["handoff_title"] = clean_title
                result["handoff_question"] = clean_title

        if kb_fallback_needed:
            fallback_query = context.get("initial_question") or question
            kb_result = generate_answer(fallback_query)
            if kb_result.get("has_sources"):
                result.update(
                    sources=kb_result.get("sources", []),
                    matches=kb_result.get("matches", []),
                    grounded=True,
                    has_sources=True,
                    llm_generated=bool(kb_result.get("llm_generated", False)),
                    answer=(
                        "Quy trình chẩn đoán có cấu trúc chưa có mục phê duyệt riêng; "
                        "hệ thống gợi ý tài liệu tham khảo từ Knowledge Base bên dưới "
                        "(nếu chưa khắc phục được, bạn có thể gửi yêu cầu cho IT):\n\n"
                        + kb_result.get("answer", "")
                    ),
                )
            else:
                result.update(
                    sources=[],
                    matches=[],
                    grounded=False,
                    has_sources=False,
                    llm_generated=False,
                )
        elif policy.get("override_rag", True):
            result.update(
                sources=[],
                matches=[],
                grounded=False,
                has_sources=False,
                llm_generated=False,
            )
        result["triage"] = incident_triage(context)

    try:
        result["session_id"] = store.save_chat_exchange(
            user["username"],
            payload.session_id,
            question,
            result["answer"],
            result.get("sources", []),
            incident_context=context,
            expected_revision=expected_revision,
            clear_incident_context=clear_stale_context and context is None,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail="Sự cố đã được cập nhật bởi yêu cầu khác.",
        ) from exc
    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy phiên hội thoại.",
        ) from exc

    result.setdefault("matches", [])
    saved_session = store.get_chat_session(user["username"], result["session_id"])
    result["assistant_message_id"] = saved_session["messages"][-1]["id"]
    return result


@router.get("/sessions")
def get_rag_sessions(request: Request) -> list[dict]:
    user = current_user(request)
    return store.list_chat_sessions(user["username"])


@router.get("/sessions/{session_id}")
def get_rag_session(request: Request, session_id: str) -> dict:
    user = current_user(request)
    session = store.get_chat_session(user["username"], session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên hội thoại.")
    context = store.get_incident_context(user["username"], session_id)
    session["diagnostic"] = snapshot(context) if context else None
    return session


@router.post("/feedback")
def provide_rag_feedback(request: Request, payload: RAGFeedback) -> dict[str, str]:
    user = current_user(request)
    if not store.set_chat_feedback(user["username"], payload.message_id, payload.feedback):
        raise HTTPException(status_code=404, detail="Không tìm thấy câu trả lời để đánh giá.")
    return {"message": "Đã ghi nhận phản hồi."}