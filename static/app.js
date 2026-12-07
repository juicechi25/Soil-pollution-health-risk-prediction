const form = document.querySelector("#prediction-form");
const result = document.querySelector("#result");
const status = document.querySelector("#status");
const submitButton = form.querySelector('[type="submit"]');
const resetButton = form.querySelector('[type="reset"]');
const fieldLabels = new Map(
  Array.from(form.querySelectorAll("label"), label => [
    label.control.name,
    label.firstChild.textContent.trim(),
  ]),
);

form.addEventListener("reset", () => {
  result.hidden = true;
  status.textContent = "";
});

form.addEventListener("submit", async event => {
  event.preventDefault();
  const inputs = Object.fromEntries(new FormData(form));
  submitButton.disabled = true;
  resetButton.disabled = true;
  result.hidden = true;
  status.textContent = "Running prediction…";

  try {
    const response = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(inputs),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Prediction unavailable.");
    }

    const heading = document.querySelector("#prediction");
    heading.textContent = `Top model label: ${data.prediction}`;
    document.querySelector("#scores").replaceChildren(...data.scores.map(({ label, score }) => {
      const item = document.createElement("li");
      item.textContent = `${label} · ${score}%`;
      return item;
    }));
    document.querySelector("#inputs").replaceChildren(...Object.entries(data.inputs).flatMap(([key, value]) => {
      const term = document.createElement("dt");
      term.textContent = fieldLabels.get(key);
      const definition = document.createElement("dd");
      definition.textContent = value;
      return [term, definition];
    }));
    result.hidden = false;
    status.textContent = "";
    heading.focus();
  } catch (error) {
    status.textContent = error instanceof SyntaxError ? "Prediction unavailable. Try again." : error.message;
  } finally {
    submitButton.disabled = false;
    resetButton.disabled = false;
  }
});
