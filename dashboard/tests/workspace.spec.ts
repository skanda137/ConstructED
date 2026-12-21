import { test, expect } from "@playwright/test";

const diagnosis = {
  misconceptions: [
    {
      id: "velocity_acceleration_confusion",
      name: "Velocity and acceleration not distinguished",
      confidence: 0.9,
    },
  ],
  is_correct: false,
  explanation: "Zero velocity does not imply zero acceleration.",
  socratic_followup: "What force still acts on the ball at the top?",
};

test("student flow, follow-up and input invalidation", async ({ page }) => {
  await page.route("**/api/diagnose", (route) =>
    route.fulfill({ json: { session_id: "browser-test-session", diagnosis } }),
  );
  await page.route("**/api/followup", (route) =>
    route.fulfill({
      json: {
        diagnosis: {
          misconceptions: [],
          is_correct: true,
          explanation: "You now distinguish velocity from acceleration.",
          socratic_followup: "",
        },
      },
    }),
  );
  await page.goto("/");
  await page.getByRole("button", { name: "Use an example" }).click();
  await page.getByRole("button", { name: "Analyze my reasoning" }).click();
  await expect(
    page.getByRole("heading", { name: "An idea worth a second look." }),
  ).toBeVisible();
  await page
    .getByLabel("What do you think now?")
    .fill("Gravity continues to accelerate it downward.");
  await page.getByRole("button", { name: "Check my new reasoning" }).click();
  await expect(
    page.getByRole("heading", { name: "A clearer understanding." }),
  ).toBeVisible();
  await page
    .getByLabel("Your answer", { exact: true })
    .fill("I changed my explanation.");
  await expect(
    page.getByRole("heading", { name: "Every answer has a story." }),
  ).toBeVisible();
});

test("custom input and rate-limit recovery preserve the answer", async ({
  page,
}) => {
  await page.route("**/api/diagnose", (route) =>
    route.fulfill({
      status: 429,
      json: {
        detail: "The AI request allowance is exhausted. Try again later.",
      },
    }),
  );
  await page.goto("/");
  await page
    .getByRole("button", { name: "Write a question", exact: true })
    .click();
  await page
    .getByLabel("Your physics question")
    .fill("An elevator rises at constant speed. Compare the forces.");
  await page.getByLabel("Correct reasoning").fill("The forces balance.");
  await page
    .getByLabel("Your answer", { exact: true })
    .fill("The upward force is greater.");
  await page.getByRole("button", { name: "Analyze my reasoning" }).click();
  await expect(page.getByRole("alert")).toContainText("allowance");
  await expect(page.getByLabel("Your answer", { exact: true })).toHaveValue(
    "The upward force is greater.",
  );
  await expect(
    page.getByRole("button", { name: "Analyze my reasoning" }),
  ).toBeEnabled();
});

test("teacher filters, chart counts, reset and CSV export stay consistent", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByRole("button", { name: /Teacher radar/ }).click();
  await expect(page.locator("tbody tr")).toHaveCount(25);
  const action = page.getByRole("region", { name: "Suggested teaching action" });
  await expect(action).toContainText("Discuss");
  await expect(action).toContainText("Try in class");
  await expect(action).toContainText("Counterexample");
  await page.getByLabel("Filter by question").selectOption("q1");
  await expect(page.locator("tbody tr")).toHaveCount(3);
  await expect(action).toContainText("velocity");
  await expect(page.locator(".focus-summary")).toContainText(
    "2responses to revisit",
  );
  await page.getByLabel("Find a student").fill("S15");
  await expect(page.locator("tbody tr")).toHaveCount(1);
  await expect(page.locator(".focus-summary")).toContainText(
    "1sound explanations",
  );
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Export responses" }).click();
  expect((await download).suggestedFilename()).toBe(
    "misconception-radar-classroom.csv",
  );
  await page.getByRole("button", { name: "Reset filters" }).click();
  await expect(page.locator("tbody tr")).toHaveCount(25);
  await page.getByLabel("Find a student").fill("no matching student");
  await expect(
    page.getByText("No responses match these filters."),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Export responses" }),
  ).toBeDisabled();
});

test("mobile navigation, library, keyboard dialog and reduced motion", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(
    page.getByRole("button", { name: "Play radar animation" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Open navigation" }).click();
  await page
    .getByRole("button", { name: "Concept library", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "The ideas behind the errors." }),
  ).toBeVisible();
  await page.getByLabel("Search concepts").fill("heavier");
  await expect(page.locator(".concept-library article")).toHaveCount(1);
  await page.getByRole("button", { name: "About this prototype" }).click();
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("dialog")).not.toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBeTruthy();
});

test("an old response never replaces edited input", async ({ page }) => {
  let release: () => void = () => {};
  const delay = new Promise<void>((r) => (release = r));
  await page.route("**/api/diagnose", async (route) => {
    await delay;
    await route.fulfill({
      json: { session_id: "old-result-session", diagnosis },
    });
  });
  await page.goto("/");
  await page.getByRole("button", { name: "Use an example" }).click();
  await page.getByRole("button", { name: "Analyze my reasoning" }).click();
  await expect(page.getByText("Looking beneath the answer.")).toBeVisible();
  await page.getByLabel("Your answer", { exact: true }).fill("A newer answer.");
  release();
  await expect(
    page.getByRole("heading", { name: "Every answer has a story." }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "An idea worth a second look." }),
  ).not.toBeVisible();
});

test("clarification abstains, then highlights the clarified reply", async ({
  page,
}) => {
  const reply = "It stops, so acceleration is zero.";
  await page.route("**/api/diagnose", (route) =>
    route.fulfill({
      json: {
        session_id: "clarify-session",
        diagnosis: {
          misconceptions: [],
          is_correct: null,
          needs_clarification: true,
          clarification_question: "Why do you think the acceleration is zero?",
          explanation: "A bare answer does not show reasoning.",
          socratic_followup: "",
        },
      },
    }),
  );
  await page.route("**/api/followup", (route) =>
    route.fulfill({
      json: {
        diagnosis: {
          ...diagnosis,
          needs_clarification: false,
          clarification_question: "",
          misconceptions: [
            {
              ...diagnosis.misconceptions[0],
              evidence_quote: "stops, so acceleration is zero",
            },
          ],
        },
      },
    }),
  );
  await page.goto("/");
  await page.getByLabel("Your answer", { exact: true }).fill("zero");
  await page.getByRole("button", { name: "Analyze my reasoning" }).click();
  await expect(
    page.getByRole("heading", { name: "Tell us a little more." }),
  ).toBeVisible();
  await expect(page.locator(".session-history")).toContainText(
    "Needs clarification",
  );
  await expect(page.locator(".concept-hit")).toHaveCount(0);
  await page.getByLabel("Explain your reasoning").fill(reply);
  await page.getByRole("button", { name: "Submit clarification" }).click();
  await expect(
    page.getByRole("heading", { name: "An idea worth a second look." }),
  ).toBeVisible();
  await expect(page.locator(".evidence-view mark")).toHaveText(
    "stops, so acceleration is zero",
  );
  await expect(page.locator(".evidence-view p")).toHaveText(reply);
  await expect(page.getByLabel("What do you think now?")).toHaveValue("");
  await page.screenshot({
    path: "../../../outputs/day23-evidence-desktop.png",
    fullPage: true,
  });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({
    path: "../../../outputs/day23-evidence-mobile.png",
    fullPage: true,
  });
});

test("overlapping repeated quotes and markup are rendered safely", async ({
  page,
}) => {
  const answer = "<script>alert(1)</script> stops stops";
  await page.route("**/api/diagnose", (route) =>
    route.fulfill({
      json: {
        session_id: "overlap-session",
        diagnosis: {
          ...diagnosis,
          needs_clarification: false,
          clarification_question: "",
          misconceptions: [
            { ...diagnosis.misconceptions[0], evidence_quote: "stops stops" },
            {
              id: "novel",
              name: null,
              confidence: 0.5,
              evidence_quote: "stops",
            },
          ],
        },
      },
    }),
  );
  await page.goto("/");
  await page.getByLabel("Your answer", { exact: true }).fill(answer);
  await page.getByRole("button", { name: "Analyze my reasoning" }).click();
  await expect(page.locator(".evidence-view p")).toHaveText(answer);
  await expect(page.locator(".evidence-view script")).toHaveCount(0);
  await expect(page.locator(".evidence-view mark")).toHaveCount(3);
});

test("an ambiguous Socratic reply can itself be clarified", async ({
  page,
}) => {
  let calls = 0;
  await page.route("**/api/diagnose", (route) =>
    route.fulfill({ json: { session_id: "later-clarification", diagnosis } }),
  );
  await page.route("**/api/followup", (route) => {
    calls++;
    return route.fulfill({
      json: {
        diagnosis:
          calls === 1
            ? {
                misconceptions: [],
                is_correct: null,
                needs_clarification: true,
                clarification_question: "What does your yes refer to?",
                explanation: "The reply is ambiguous.",
                socratic_followup: "",
              }
            : {
                misconceptions: [],
                is_correct: true,
                needs_clarification: false,
                clarification_question: "",
                explanation: "Gravity still accelerates the ball.",
                socratic_followup: "",
              },
      },
    });
  });
  await page.goto("/");
  await page.getByRole("button", { name: "Use an example" }).click();
  await page.getByRole("button", { name: "Analyze my reasoning" }).click();
  await page.getByLabel("What do you think now?").fill("yes");
  await page.getByRole("button", { name: "Check my new reasoning" }).click();
  await page
    .getByLabel("Explain your reasoning")
    .fill("Gravity still acts, so acceleration is downward.");
  await expect(page.getByLabel("Explain your reasoning")).toHaveValue(
    "Gravity still acts, so acceleration is downward.",
  );
  await page.getByRole("button", { name: "Submit clarification" }).click();
  await expect(
    page.getByRole("heading", { name: "Your reasoning looks sound." }),
  ).toBeVisible();
});

test("fresh question unlocks after corrected reasoning and resets on editing", async ({
  page,
}) => {
  await page.route("**/api/diagnose", (route) =>
    route.fulfill({ json: { session_id: "transfer-test-session", diagnosis } }),
  );
  const sound = {
    misconceptions: [],
    is_correct: true,
    needs_clarification: false,
    clarification_question: "",
    explanation: "Sound reasoning.",
    socratic_followup: "",
  };
  await page.route("**/api/followup", (route) =>
    route.fulfill({
      json: {
        diagnosis: sound,
        transfer_question: {
          id: "t6",
          prompt:
            "A cart momentarily stops on an incline. Which way is acceleration?",
        },
      },
    }),
  );
  await page.route("**/api/transfer", (route) =>
    route.fulfill({ json: { diagnosis: sound } }),
  );
  await page.goto("/");
  await page.getByRole("button", { name: "Use an example" }).click();
  await page.getByRole("button", { name: "Analyze my reasoning" }).click();
  await expect(
    page.getByRole("region", { name: "Fresh question check" }),
  ).toHaveCount(0);
  await page.getByLabel("What do you think now?").fill("Gravity acts.");
  await page.getByRole("button", { name: "Check my new reasoning" }).click();
  await page
    .getByLabel("Your reasoning on the fresh question")
    .fill("Downhill because gravity acts.");
  await page.getByRole("button", { name: "Check fresh reasoning" }).click();
  await expect(
    page.getByText("Sound reasoning on a fresh problem"),
  ).toBeVisible();
  await page
    .getByLabel("Your answer", { exact: true })
    .fill("Edited reasoning");
  await expect(
    page.getByRole("region", { name: "Fresh question check" }),
  ).toHaveCount(0);
});
