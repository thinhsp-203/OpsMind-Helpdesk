// Keep implementation names private; expose only the existing window API.
(() => {
function translateText(text) {
  return typeof window !== "undefined" && window.helpdeskI18n?.translate
    ? window.helpdeskI18n.translate(text)
    : text;
}

async function loadAdminUsers() {
  try {
    const users = await api("/admin/users");
    const list = byId("adminUserList");
    list.replaceChildren();
    users.forEach((user) => {
      const row = node("div", "admin-user-row");
      const identity = node("div", "admin-user-identity");
      identity.append(
        node("strong", "", user.full_name || user.username),
        node(
          "span",
          "",
          `${user.username} · ${user.email || "Chưa có email"} · ${user.department || "Chưa có phòng ban"}`
        )
      );
      const actions = node("div", "admin-user-actions");
      const profileDetails = document.createElement("details");
      profileDetails.className = "admin-profile-details";
      profileDetails.append(node("summary", "", "Sửa hồ sơ"));
      const profileForm = document.createElement("form");
      profileForm.className = "admin-profile-form";
      profileForm.dataset.username = user.username;
      [
        ["full_name", "Họ tên", user.full_name],
        ["email", "Email", user.email],
        ["department", "Phòng ban", user.department],
        ["phone", "Điện thoại", user.phone],
      ].forEach(([name, label, value]) => {
        const input = document.createElement("input");
        input.name = name;
        input.value = value || "";
        input.maxLength = name === "email" ? 254 : name === "phone" ? 40 : 120;
        if (name === "email") input.type = "email";
        const translatedLabel = translateText(label);
        input.setAttribute("aria-label", `${translatedLabel} ${user.username}`);
        input.placeholder = translatedLabel;
        profileForm.append(input);
      });
      const saveProfile = node("button", "button button-soft", "Lưu hồ sơ");
      saveProfile.type = "submit";
      profileForm.append(saveProfile);
      profileForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const form = event.currentTarget;
        const payload = Object.fromEntries(new FormData(form).entries());
        try {
          await api(`/admin/users/${encodeURIComponent(form.dataset.username)}`, {
            method: "PATCH",
            body: JSON.stringify(payload),
          });
          await loadAdminUsers();
        } catch (error) {
          if (error?.sessionExpired || state.token === "") return;
          alertUser(error.message);
        }
      });
      profileDetails.append(profileForm);
      const resetDetails = document.createElement("details");
      resetDetails.className = "admin-profile-details";
      resetDetails.append(node("summary", "", "Đặt lại MK"));
      const resetForm = document.createElement("form");
      resetForm.className = "admin-profile-form";
      resetForm.dataset.username = user.username;

      const resetInput = document.createElement("input");
      resetInput.type = "password";
      resetInput.name = "new_password";
      resetInput.placeholder = translateText("Mật khẩu mới (tối thiểu 12 ký tự)");
      resetInput.required = true;
      resetInput.minLength = 12;
      resetInput.maxLength = 200;
      resetInput.setAttribute("aria-label", translateText(`Mật khẩu mới ${user.username}`));

      const forceLabel = document.createElement("label");
      const forceCheckbox = document.createElement("input");
      forceCheckbox.type = "checkbox";
      forceCheckbox.name = "force_password_change";
      forceCheckbox.checked = true;
      forceLabel.append(forceCheckbox, node("span", "", "Buộc đổi khi đăng nhập"));

      const resetBtn = node("button", "button button-soft", "Lưu mật khẩu");
      resetBtn.type = "submit";

      const generateLinkBtn = node("button", "button button-quiet", "Tạo mã khôi phục (IT cấp mã)");
      generateLinkBtn.type = "button";
      generateLinkBtn.style.marginTop = "4px";
      generateLinkBtn.addEventListener("click", async () => {
        try {
          const res = await api(`/admin/users/${encodeURIComponent(user.username)}/create-reset-token`, {
            method: "POST",
          });
          const info = `Liên kết đặt lại mật khẩu cho ${user.username} (hiệu lực ${res.expires_minutes} phút):\n\n${res.reset_link}\n\nMã token: ${res.token}`;
          if (navigator.clipboard && navigator.clipboard.writeText) {
            try {
              await navigator.clipboard.writeText(res.reset_link);
              alertUser(`${info}\n\n(Đã sao chép liên kết vào clipboard)`);
              return;
            } catch {
              // fallback to alert
            }
          }
          alertUser(info);
        } catch (error) {
          if (error?.sessionExpired || state.token === "") return;
          alertUser(error.message);
        }
      });

      resetForm.append(resetInput, forceLabel, resetBtn, generateLinkBtn);
      resetForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        try {
          const res = await api(`/admin/users/${encodeURIComponent(user.username)}/reset-password`, {
            method: "POST",
            body: JSON.stringify({
              new_password: resetInput.value,
              force_change: forceCheckbox.checked,
            }),
          });
          const isSelf = (user.username || "").toLowerCase() === (state.user?.username || "").toLowerCase();
          if (isSelf) {
            alertUser("Đổi mật khẩu tài khoản hiện tại thành công. Vui lòng đăng nhập lại.");
            signOut();
            if (byId("username")) {
              byId("username").value = user.username;
            }
            if (byId("password")) {
              byId("password").value = "";
              byId("password").focus();
            }
            setMessage("loginMessage", "Đổi mật khẩu thành công. Vui lòng đăng nhập lại với mật khẩu mới.", false);
            return;
          }
          alertUser(res?.message || "Đổi mật khẩu thành công.");
          resetForm.reset();
          forceCheckbox.checked = true;
          resetDetails.removeAttribute("open");
          await loadAccountAuditLogs();
        } catch (error) {
          if (error?.sessionExpired || state.token === "") return;
          alertUser(error.message);
        }
      });
      resetDetails.append(resetForm);

      const roleSelect = document.createElement("select");
      roleSelect.setAttribute("aria-label", translateText(`Vai trò ${user.username}`));
      Object.entries(roleLabels).forEach(([value, label]) => {
        const option = node("option", "", label);
        option.value = value;
        option.selected = user.role === value;
        roleSelect.append(option);
      });
      const saveRole = node("button", "button button-quiet", "Lưu vai trò");
      saveRole.type = "button";
      saveRole.addEventListener("click", async () => {
        try {
          await api(`/admin/users/${encodeURIComponent(user.username)}`, {
            method: "PATCH",
            body: JSON.stringify({ role: roleSelect.value }),
          });
          await loadAdminUsers();
          state.staff = await api("/staff");
        } catch (error) {
          if (error?.sessionExpired || state.token === "") return;
          alertUser(error.message);
        }
      });
      const activeButton = node(
        "button",
        "button button-quiet",
        user.is_active ? "Khóa" : "Mở khóa"
      );
      activeButton.type = "button";
      activeButton.addEventListener("click", async () => {
        try {
          await api(`/admin/users/${encodeURIComponent(user.username)}`, {
            method: "PATCH",
            body: JSON.stringify({ is_active: !user.is_active }),
          });
          await loadAdminUsers();
          state.staff = await api("/staff");
        } catch (error) {
          if (error?.sessionExpired || state.token === "") return;
          alertUser(error.message);
        }
      });
      actions.append(roleSelect, saveRole, activeButton);
      if (user.username !== state.user?.username) {
        const deleteButton = node("button", "button button-quiet", "Xóa vĩnh viễn");
        deleteButton.type = "button";
        deleteButton.addEventListener("click", async () => {
          const confirmation = window.prompt(translateText(`Xóa vĩnh viễn ${user.username}? Thông tin đăng nhập, hồ sơ và hội thoại riêng sẽ bị xóa. Ticket/bình luận vẫn giữ với danh tính ẩn danh; nội dung do người dùng viết vẫn còn. Nhập chính xác tên tài khoản để xác nhận:`));
          if (confirmation !== user.username) return;
          deleteButton.disabled = true;
          try {
            const response = await api(`/admin/users/${encodeURIComponent(user.username)}`, {
              method: "DELETE", body: JSON.stringify({confirm_username: confirmation}),
            });
            await loadAdminUsers();
            state.staff = await api("/staff");
            await loadTickets();
            alertUser(response.message);
          } catch (error) {
            if (error?.sessionExpired || state.token === "") return;
            alertUser(error.message);
          } finally {
            deleteButton.disabled = false;
          }
        });
        actions.append(deleteButton);
      }
      row.append(
        identity,
        profileDetails,
        resetDetails,
        node("span", "", user.is_active ? "Hoạt động" : "Đã khóa"),
        actions
      );
      list.append(row);
    });
    await loadAccountAuditLogs();
  } catch (error) {
    if (error?.sessionExpired || state.token === "") return;
    byId("adminUserList").replaceChildren(node("span", "muted", error.message));
  }
}

const accountAuditActionLabels = {
  account_created: "Tạo tài khoản",
  role_changed: "Đổi vai trò",
  active_status_changed: "Đổi trạng thái hoạt động",
  admin_password_reset: "Admin đặt lại mật khẩu",
  password_changed: "Đổi mật khẩu",
  password_reset_by_token: "Đặt lại mật khẩu bằng mã khôi phục",
  email_changed: "Cập nhật email",
  account_deleted: "Xóa tài khoản",
};

function formatAccountAuditDetails(entry) {
  const details = entry?.details && typeof entry.details === "object" ? entry.details : {};
  const translate = (text) =>
    typeof window !== "undefined" && window.helpdeskI18n?.translate
      ? window.helpdeskI18n.translate(text)
      : text;
  const roles = typeof roleLabels !== "undefined"
    ? roleLabels
    : { user: "Nhân viên", agent: "IT Support", admin: "Quản trị IT" };
  switch (entry?.action) {
    case "account_created":
      return details.role ? translate(roles[details.role] || details.role) : "";
    case "role_changed":
      return `${translate(roles[details.from_role] || details.from_role || "?")} → ${translate(roles[details.to_role] || details.to_role || "?")}`;
    case "active_status_changed":
      return `${translate(details.from_active ? "Hoạt động" : "Đã khóa")} → ${translate(details.to_active ? "Hoạt động" : "Đã khóa")}`;
    case "email_changed":
      return `${details.from_email || "—"} → ${details.to_email || "—"}`;
    case "admin_password_reset":
    case "password_changed":
    case "password_reset_by_token":
      return details.force_password_change ? translate("Buộc đổi khi đăng nhập") : "";
    case "account_deleted": {
      const modeLabel = translate(details.mode === "self" ? "Tự xóa" : "Admin xóa");
      return details.anonymized_as ? `${modeLabel} (${details.anonymized_as})` : modeLabel;
    }
    default:
      return "";
  }
}

async function loadAccountAuditLogs() {
  const list = byId("accountAuditLogList");
  if (!list) return;
  const locale = () =>
    typeof window !== "undefined" && window.helpdeskI18n?.locale
      ? window.helpdeskI18n.locale()
      : "vi-VN";
  try {
    const logs = await api("/admin/account-audit-logs?limit=30");
    const items = Array.isArray(logs) ? logs : [];
    list.replaceChildren();
    if (!items.length) {
      list.append(node("span", "muted", "Chưa có nhật ký kiểm toán tài khoản."));
      return;
    }
    items.forEach((entry) => {
      const row = node("div", "account-audit-row");
      row.dataset.action = entry.action || "";
      const meta = node("div", "account-audit-meta");
      const titleRow = node("div", "account-audit-title-row");
      const actionLabel = accountAuditActionLabels[entry.action] || entry.action || "";
      titleRow.append(
        node("strong", "", actionLabel),
        node("span", "account-audit-target", entry.target_user || ""),
        node("code", "account-audit-code", entry.action || "")
      );
      const subRow = node("div", "account-audit-sub");
      const parts = [];
      if (entry.actor) {
        parts.push(node("span", "", "Thực hiện:"), node("strong", "", entry.actor));
      }
      if (entry.timestamp) {
        if (parts.length) parts.push(document.createTextNode(" · "));
        parts.push(document.createTextNode(new Date(entry.timestamp).toLocaleString(locale())));
      }
      const detailSummary = formatAccountAuditDetails(entry);
      if (detailSummary) {
        if (parts.length) parts.push(document.createTextNode(" · "));
        parts.push(document.createTextNode(detailSummary));
      }
      subRow.append(...parts);
      meta.append(titleRow, subRow);
      row.append(meta);
      list.append(row);
    });
  } catch (error) {
    if (error?.sessionExpired || (typeof state !== "undefined" && state.token === "")) return;
    list.replaceChildren(node("span", "muted", error.message));
  }
}

async function createAdminUser(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const payload = Object.fromEntries(new FormData(form).entries());
  try {
    await api("/admin/users", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    form.reset();
    setMessage("adminUserMessage", "Đã tạo tài khoản.", false);
    await loadAdminUsers();
    state.staff = await api("/staff");
    await loadTickets();
  } catch (error) {
    if (error?.sessionExpired || state.token === "") return;
    setMessage("adminUserMessage", error.message);
  }
}

if (typeof window !== "undefined") {
  window.loadAdminUsers = loadAdminUsers;
  window.createAdminUser = createAdminUser;
  window.loadAccountAuditLogs = loadAccountAuditLogs;
}
})();
