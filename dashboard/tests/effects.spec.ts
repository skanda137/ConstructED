import { test, expect } from "@playwright/test";

const wrong = {
  misconceptions: [
    {
      id: "novel",
      name: null,
      confidence: 0.9,
      evidence_quote: "with no air there is no gravity",
    },
  ],
  is_correct: false,
  needs_clarification: false,
  clarification_question: "",
  explanation: "Removing air does not remove gravity.",
  socratic_followup: "Would the balls fall at all?",
};
const sound = {
  ...wrong,
  misconceptions: [],
  is_correct: true,
  explanation: "Sound.",
  socratic_followup: "",
};
const moon = { id: "t3", prompt: "On the Moon, which rock lands first?" };

test("one tap runs the demo and the Moon scene waits for a sound answer", async ({
  page,
}) => {
  let sent: unknown;
  let transfer = wrong;
  await page.route("**/api/diagnose", (route) => {
    sent = route.request().postDataJSON();
    return route.fulfill({
      json: { session_id: "browser-test-session", diagnosis: wrong },
    });
  });
  await page.route("**/api/followup", (route) =>
    route.fulfill({ json: { diagnosis: sound, transfer_question: moon } }),
  );
  await page.route("**/api/transfer", (route) =>
    route.fulfill({ json: { diagnosis: transfer } }),
  );
  await page.goto("/");
  await page.getByRole("button", { name: "See it work" }).click();
  await expect(page.locator("mark").last()).toHaveText(
    "with no air there is no gravity",
  );
  expect(sent).toEqual({
    question_id: "q3",
    answer:
      "They land together because with no air there is no gravity, so weight stops mattering.",
  });
  await page.getByLabel("What do you think now?").fill("Gravity still acts.");
  await page.getByRole("button", { name: "Check my new reasoning" }).click();
  await expect(page.getByLabel("Fresh question check")).toBeVisible();
  await expect(page.locator(".moon")).toHaveCount(0);

  const answer = page.getByLabel("Your reasoning on the fresh question");
  await answer.fill("The heavy one.");
  await page.getByRole("button", { name: "Check fresh reasoning" }).click();
  await expect(page.getByText("Keep exploring the concept")).toBeVisible();
  await expect(page.locator(".moon")).toHaveCount(0);

  transfer = sound;
  await answer.fill("Together, because gravity still acts.");
  await page.getByRole("button", { name: "Check fresh reasoning" }).click();
  await expect(page.locator(".moon")).toBeVisible();
  await page.getByRole("button", { name: "Replay" }).click();
  await expect(page.locator(".moon")).toBeVisible();
});

test("answer X-ray works from the keyboard and is complete with reduced motion", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  const xray = page.getByLabel("Reveal the reasoning behind the answer");
  await expect(xray).toHaveValue("100");
  await xray.focus();
  await page.keyboard.press("Home");
  await expect(xray).toHaveValue("0");
  await expect(xray).toHaveAttribute(
    "aria-valuetext",
    "Only the answer is visible",
  );
  await page.keyboard.press("ArrowRight");
  await expect(xray).toHaveValue("5");
  await expect(
    page.getByRole("button", { name: "Play radar animation" }),
  ).toBeVisible();
  await expect(page.locator(".exploded")).toHaveCSS("--spread", "1");
});

for (const [width, height] of [
  [360, 740],
  [390, 844],
  [768, 1024],
  [1366, 650],
  [1920, 1080],
]) {
  test(`demo button is on the first screen at ${width}px with no sideways scroll`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height });
    await page.goto("/");
    await expect(
      page.getByRole("button", { name: "See it work" }),
    ).toBeInViewport({ ratio: 1 });
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth - window.innerWidth,
      ),
    ).toBeLessThanOrEqual(0);
  });
}

test("teacher sees what students wrote and can copy a lesson plan", async ({
  page,
}) => {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, "clipboard", {
      value: {
        writeText: async (text: string) => {
          (window as unknown as { copied: string }).copied = text;
        },
      },
    });
  });
  await page.goto("/?view=teacher");
  await expect(page.locator("tbody tr").first()).toContainText(
    "otherwise it would just stop right away",
  );
  await page.getByRole("button", { name: "Copy lesson plan" }).click();
  await expect(page.getByRole("button", { name: "Plan copied" })).toBeVisible();
  expect(
    await page.evaluate(() => (window as unknown as { copied: string }).copied),
  ).toContain("Try in class:");
});
