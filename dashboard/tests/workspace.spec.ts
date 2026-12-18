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
  await page.getByLabel("Filter by question").selectOption("q1");
  await expect(page.locator("tbody tr")).toHaveCount(3);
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
