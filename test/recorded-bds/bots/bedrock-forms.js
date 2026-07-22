"use strict";

const assert = require("assert");
const fs = require("fs");
const path = require("path");
const localLibrary = path.resolve(__dirname, "..", "..", "..", "..", "prismarine-bedrock");
const prismarineBedrock = fs.existsSync(path.join(localLibrary, "package.json"))
  ? require(localLibrary)
  : require("prismarine-bedrock");
const { BotState, bedrockVersionFromEnv } = prismarineBedrock;
const { disconnectQuietly, wait } = require("./helpers");

function botOptions() {
  return {
    host: process.env.HOST || "localhost",
    port: Number(process.env.PORT || 19132),
    username: process.env.BOT_USERNAME || "OpBot",
    offline: process.env.OFFLINE !== "false",
    version: bedrockVersionFromEnv()
  };
}

function waitForSpawn(bot, timeoutMs = 30000) {
  return new Promise((resolve, reject) => {
    const timeout = setTimeout(() => reject(new Error("Timed out waiting for forms scenario bot spawn")), timeoutMs);
    bot.client.once("spawn", () => {
      clearTimeout(timeout);
      resolve();
    });
  });
}

async function connectBot() {
  const bot = new BotState(botOptions());
  bot.start();
  await waitForSpawn(bot);
  assert(bot.forms, "forms builtin was not loaded");
  return bot;
}

async function formWithTitle(bot, title) {
  return bot.waitForForm({
    timeoutMs: 30000,
    predicate: form => form.title === title
  });
}

async function actionForm(bot) {
  const form = await formWithTitle(bot, "Minigames");
  assert.strictEqual(form.type, "simple");
  assert.deepStrictEqual(form.controls.map(control => control.type), ["header", "label", "divider", "button", "button"]);
  assert.deepStrictEqual(form.getButtons().map(button => button.text), ["Spleef", "Murder Mystery"]);
  assert.strictEqual(form.buttons[0].image?.type, "path");
  assert.strictEqual(form.buttons[1].image?.type, "url");
  const selected = form.clickButtonByText("spleef", { exact: true });
  assert.strictEqual(selected.id, 0);
}

async function firstMessageButton(bot) {
  const form = await formWithTitle(bot, "First choice");
  assert.strictEqual(form.type, "modal");
  assert.deepStrictEqual(form.getButtons().map(button => button.text), ["Continue", "Stop"]);
  form.clickButtonById(0);
}

async function secondMessageButtonByFormId(bot) {
  const form = await formWithTitle(bot, "Second choice by form id");
  assert.strictEqual(bot.forms.getById(form.id), form);
  bot.forms.respondById(form.id, false);
}

async function customForm(bot) {
  const form = await formWithTitle(bot, "All custom controls");
  assert.strictEqual(form.type, "custom");
  assert.deepStrictEqual(form.components.map(component => component.type), [
    "header", "label", "divider", "dropdown", "input", "toggle", "slider", "step_slider"
  ]);
  assert.strictEqual(form.submitButton, "Save profile");
  form.respond([null, null, null, 0, "Bot", false, 7.5, 1]);
}

async function clientClose(bot) {
  const form = await formWithTitle(bot, "Client close");
  const packet = form.close();
  assert.strictEqual(packet.has_response_data, false);
  assert.strictEqual(packet.cancel_reason, "closed");
}

async function clientBusy(bot) {
  const form = await formWithTitle(bot, "Client busy");
  const packet = form.busy();
  assert.strictEqual(packet.has_response_data, false);
  assert.strictEqual(packet.cancel_reason, "busy");
}

async function serverForcedClose(bot) {
  const closeEvent = new Promise((resolve, reject) => {
    const timeout = setTimeout(() => reject(new Error("Timed out waiting for server-forced form close")), 10000);
    bot.once("formsClosed", forms => {
      clearTimeout(timeout);
      resolve(forms);
    });
  });
  const form = await formWithTitle(bot, "Server-forced close");
  const forms = await closeEvent;
  assert(forms.includes(form));
  assert.strictEqual(form.status, "closed_by_server");
  assert.strictEqual(bot.forms.getById(form.id), null);
}

async function main() {
  const bot = await connectBot();
  try {
    await actionForm(bot);
    await firstMessageButton(bot);
    await secondMessageButtonByFormId(bot);
    await customForm(bot);
    await clientClose(bot);
    await clientBusy(bot);
    await serverForcedClose(bot);
    await wait(1500);
  } finally {
    disconnectQuietly(bot, "bedrock forms scenario complete");
  }
}

main().catch(error => {
  console.error(error.stack || error.message);
  process.exit(1);
});
