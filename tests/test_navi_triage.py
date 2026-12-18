"""Test Phase 4 Navi IT Helpdesk Auto-Triage classification and resolution scopes."""

from app.rag import generate_answer


def test_triage_six_navi_categories() -> None:
    # 1. Windows
    win = generate_answer("Máy tính bị màn hình xanh chết chóc BSOD và khởi động lại")
    assert win["triage"]["navi_category"] == "Windows"
    assert win["triage"]["resolution_scope"] in {"SELF_SERVICE", "ESCALATE_IT"}

    # 2. Office (2016/19/21/365)
    office = generate_answer("Outlook không gửi và nhận được thư mới, báo lỗi kết nối máy chủ mail")
    assert office["triage"]["navi_category"] == "Office (2016/19/21/365)"

    # 3. Teams
    teams = generate_answer("Không nhận được thông báo xác thực login approval trên Microsoft Authenticator")
    assert teams["triage"]["navi_category"] == "Teams"

    # 4. Máy in & Photo
    printer = generate_answer("Máy in bị kẹt lệnh trong hàng đợi print spooler")
    assert printer["triage"]["navi_category"] == "Máy in & Photo"

    # 5. Mạng (LAN/Wi-Fi Nội bộ/Khách)
    network = generate_answer("Dây cáp mạng cắm vào máy tính nhưng biểu tượng mạng hiện quả cầu có dấu gạch chéo")
    assert network["triage"]["navi_category"] == "Mạng (LAN/Wi-Fi Nội bộ/Khách)"

    # 6. VPN & NAS
    nas = generate_answer("Không thể truy cập vào thư mục dùng chung trên máy chủ lưu trữ NAS")
    assert nas["triage"]["navi_category"] == "VPN & NAS"


def test_resolution_scope_self_service_vs_escalate_it() -> None:
    # Self-service: Print spooler queue troubleshooting
    printer = generate_answer("Lệnh in bị kẹt trong hàng đợi print spooler không in ra được")
    assert printer["triage"]["resolution_scope"] == "SELF_SERVICE"

    # Self-service: Ethernet cable re-plug
    cable = generate_answer("Cáp mạng cắm vào máy tính nhưng hiện biểu tượng quả cầu gạch chéo")
    assert cable["triage"]["resolution_scope"] == "SELF_SERVICE"

    # Escalate IT: NAS folder permission / access denied
    nas_perm = generate_answer("Thư mục dùng chung trên mạng báo lỗi Access Denied không có quyền ghi dữ liệu")
    assert nas_perm["triage"]["resolution_scope"] == "ESCALATE_IT"
    assert "NAS" in nas_perm["triage"]["escalation_reason"] or "phân quyền" in nas_perm["triage"]["escalation_reason"].lower()

    # Escalate IT: AD Account Lockout (requires Domain Admin)
    lockout = generate_answer("Tài khoản của tôi bị khóa sau khi gõ sai mật khẩu nhiều lần")
    assert lockout["triage"]["resolution_scope"] == "ESCALATE_IT"
    assert "Active Directory" in lockout["triage"]["escalation_reason"]

    # Escalate IT: BitLocker 48-digit key (requires IT Admin key retrieval)
    bitlocker = generate_answer("Laptop yêu cầu nhập mã BitLocker Recovery Key 48 số")
    assert bitlocker["triage"]["resolution_scope"] == "ESCALATE_IT"
    assert "BitLocker" in bitlocker["triage"]["escalation_reason"]

    # Escalate IT: VPN request (policy restricted to Reception & IT)
    vpn_req = generate_answer("Yêu cầu cấp tài khoản VPN mới để làm việc tại nhà")
    assert vpn_req["triage"]["resolution_scope"] == "ESCALATE_IT"
    assert "Lễ tân và IT" in vpn_req["triage"]["escalation_reason"]

    # Escalate IT: Broken hardware / photocopier breakdown
    hardware = generate_answer("Máy photocopy bị hỏng phần cứng và kẹt giấy nặng bốc khói")
    assert hardware["triage"]["resolution_scope"] == "ESCALATE_IT"


def test_triage_backward_compatibility() -> None:
    """Verify legacy triage fields category and priority remain intact."""
    ans = generate_answer("Máy in bị kẹt lệnh")
    triage = ans["triage"]
    assert triage["category"] == "hardware"
    assert triage["priority"] in {"low", "medium", "high", "urgent"}
    assert triage["requires_confirmation"] is True
    assert "navi_category" in triage
    assert "priority_label" in triage
    assert "resolution_scope" in triage


def test_triage_paper_jam_does_not_match_offline_runbook() -> None:
    """Paper-jam queries must not match printer_offline_status.md and must triage as printer/IT escalation."""
    for query in ("Kẹt giấy in", "Giấy in bị kẹt", "Máy in bị kẹt giấy"):
        result = generate_answer(query)
        assert result["grounded"] is False
        assert result["sources"] == []
        assert "printer_offline_status.md" not in str(result)
        triage = result["triage"]
        assert triage["category"] == "hardware"
        assert triage["navi_category"] == "Máy in & Photo"
        assert triage["resolution_scope"] == "ESCALATE_IT"


def test_triage_printer_connectivity_incident_priority_and_category() -> None:
    """Printer connectivity incident with diagnostic facts classifies as Máy in & Photo and P2 · Cao."""
    from app.assistant_policy import diagnose, incident_triage

    first = diagnose("Không kết nối máy in được")
    assert first is not None and first["state"] == "CLARIFY"
    handoff_turn = diagnose(
        "Dữ kiện kiểm tra",
        context=first["context"],
        answers={"connection": "network", "scope": "single", "panel": "unknown"},
    )
    assert handoff_turn is not None and handoff_turn["state"] == "HANDOFF_PREVIEW"
    triage = incident_triage(handoff_turn["context"])
    assert triage["category"] == "hardware"
    assert triage["navi_category"] == "Máy in & Photo"
    assert triage["priority"] == "high"
    assert triage["priority_label"] == "P2 · Cao"
    assert triage["resolution_scope"] == "ESCALATE_IT"

