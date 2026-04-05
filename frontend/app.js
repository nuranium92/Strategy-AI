function setQuery(btn) {
  document.getElementById("query-input").value = btn.textContent.trim();
}

async function submitQuery() {
  const input = document.getElementById("query-input");
  const query = input.value.trim();

  if (!query) {
    showError("Zəhmət olmasa sual daxil edin.");
    return;
  }

  const btn = document.getElementById("submit-btn");
  const btnText = document.getElementById("btn-text");
  const btnIcon = document.getElementById("btn-icon");
  const spinner = document.getElementById("spinner");
  const answerBox = document.getElementById("answer-box");
  const answerText = document.getElementById("answer-text");
  const errorBox = document.getElementById("error-box");

  btn.disabled = true;
  btnText.textContent = "Cavab axtarılır...";
  btnIcon.classList.add("hidden");
  spinner.classList.remove("hidden");
  answerBox.classList.add("hidden");
  errorBox.classList.add("hidden");

  try {
    const response = await fetch("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || "Server xətası baş verdi.");
    }

    const data = await response.json();
    answerText.textContent = data.answer;
    answerBox.classList.remove("hidden");

  } catch (err) {
    showError(err.message);
  } finally {
    btn.disabled = false;
    btnText.textContent = "Cavab Al";
    btnIcon.classList.remove("hidden");
    spinner.classList.add("hidden");
  }
}

function showError(message) {
  const errorBox = document.getElementById("error-box");
  const errorText = document.getElementById("error-text");
  errorText.textContent = message;
  errorBox.classList.remove("hidden");
}

document.getElementById("query-input").addEventListener("keydown", function (e) {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    submitQuery();
  }
});