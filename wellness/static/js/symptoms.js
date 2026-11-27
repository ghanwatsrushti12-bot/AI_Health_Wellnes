/* Symptom log form check and history deletes. */
(() => {
  const form = document.getElementById("symptom-form");
  if (form) {
    form.addEventListener("submit", (e) => {
      if (!form.querySelector('input[name="symptoms"]:checked')) {
        e.preventDefault();
        toast("Select at least one symptom.", "error");
      } else if (!form.querySelector('input[name="severity"]:checked')) {
        e.preventDefault();
        toast("Choose a pain / severity level from 1 to 5.", "error");
      }
    });
  }

  document.querySelectorAll("[data-delete-entry]").forEach((btn) => btn.addEventListener("click", async () => {
    if (!(await askConfirm(btn.dataset.confirm))) return;
    try {
      await api(`/api/symptoms/${btn.dataset.deleteEntry}`, { method: "DELETE" });
      btn.closest("[data-entry]").remove();
      toast("Entry deleted.", "success");
      if (!document.querySelector("[data-entry]")) location.reload();
    } catch (err) { toast(err.message, "error"); }
  }));
})();
