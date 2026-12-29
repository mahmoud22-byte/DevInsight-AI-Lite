// Handle quick status updates via Fetch API with HTTP status checking
async function updateIssueStatus(issueId, newStatus) {
  const feedbackEl = document.getElementById("action-feedback");
  if (!feedbackEl) return;

  try {
    const response = await fetch(`/issues/${issueId}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: newStatus }),
    });

    if (!response.ok) {
      let detail = `HTTP ${response.status}`;
      try {
        const errData = await response.json();
        if (errData.detail) detail = errData.detail;
      } catch (_) {}
      feedbackEl.innerHTML = `<div class="alert alert-danger alert-dismissible fade show" role="alert">
        Failed to update status: ${detail}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
      </div>`;
      return;
    }

    window.location.href = `/issues/${issueId}/view?msg=Status+updated+to+${encodeURIComponent(newStatus)}`;
  } catch (err) {
    feedbackEl.innerHTML = `<div class="alert alert-danger alert-dismissible fade show" role="alert">
      Network error while updating status. Please try again.
      <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    </div>`;
  }
}

async function deleteIssueConfirm(issueId) {
  if (!confirm(`Are you sure you want to delete issue #${issueId}?`)) return;
  const feedbackEl = document.getElementById("action-feedback");

  try {
    const response = await fetch(`/issues/${issueId}`, { method: "DELETE" });
    if (!response.ok) {
      let detail = `HTTP ${response.status}`;
      try {
        const errData = await response.json();
        if (errData.detail) detail = errData.detail;
      } catch (_) {}
      if (feedbackEl) {
        feedbackEl.innerHTML = `<div class="alert alert-danger" role="alert">Delete failed: ${detail}</div>`;
      }
      return;
    }
    window.location.href = `/?msg=Issue+%23${issueId}+deleted+successfully`;
  } catch (err) {
    if (feedbackEl) {
      feedbackEl.innerHTML = `<div class="alert alert-danger" role="alert">Network error while deleting issue.</div>`;
    }
  }
}
