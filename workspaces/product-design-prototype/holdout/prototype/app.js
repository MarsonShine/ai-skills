"use strict";

const rooms = [{ id: "songjian", name: "松间" }, { id: "tinglan", name: "汀兰" }];
const periods = [{ id: "0900", label: "09:00–09:30" }, { id: "0930", label: "09:30–10:00" }];
const slots = rooms.flatMap(room => periods.map(period => ({
  id: room.id + "-" + period.id, room, period
})));
const prefix = "room-review:12-09:v1:";
const seed = "songjian-0900";
const memory = new Set();
let persistent = true;
let currentView = "schedule";
let selected = null;
const byId = id => document.getElementById(id);

function showMessage(message = "") {
  byId("notice").textContent = message;
  byId("notice").hidden = !message;
}
function useMemory() {
  persistent = false;
  byId("storage-warning").hidden = false;
}
function readState() {
  if (persistent) {
    try {
      const saved = slots.filter(slot => slot.id !== seed && localStorage.getItem(prefix + slot.id) === "demo");
      memory.clear();
      saved.forEach(slot => memory.add(slot.id));
    } catch { useMemory(); }
  }
  return new Set(memory);
}
function saveSlot(id) {
  if (persistent) {
    try { localStorage.setItem(prefix + id, "demo"); }
    catch { useMemory(); }
  }
  memory.add(id);
}
function clearBookings() {
  if (persistent) {
    try { slots.forEach(slot => localStorage.removeItem(prefix + slot.id)); }
    catch { useMemory(); }
  }
  memory.clear();
}

function render() {
  const own = readState();
  const showingSchedule = currentView === "schedule";
  byId("schedule").hidden = !showingSchedule;
  byId("mine").hidden = showingSchedule;
  byId("heading").textContent = showingSchedule ? "今日空档" : "我的预约";
  byId("intro").textContent = showingSchedule ? "选择一个可预约的半小时时段。" : "查看演示用户在 12 月 9 日的会议室预约。";
  document.querySelectorAll("nav button").forEach(button => {
    if (button.dataset.view === currentView) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
  });
  byId("count").textContent = "可预约 " + (slots.length - 1 - own.size) + " / " + slots.length;
  byId("grid").replaceChildren();
  rooms.forEach(room => {
    const tr = document.createElement("tr");
    const heading = document.createElement("th");
    heading.scope = "row";
    heading.textContent = room.name;
    tr.append(heading);
    slots.filter(slot => slot.room === room).forEach(slot => {
      const other = slot.id === seed;
      const mine = own.has(slot.id);
      const label = other ? "已占用" : mine ? "我已预约" : "可预约";
      const cell = document.createElement("td");
      const button = document.createElement("button");
      button.type = "button";
      button.className = "slot" + (other ? " other" : mine ? " demo" : "");
      button.disabled = other || mine;
      button.dataset.slot = slot.id;
      button.setAttribute("aria-label", room.name + " " + slot.period.label + " " + label);
      if (!button.disabled) button.setAttribute("aria-pressed", String(selected === slot));
      const status = document.createElement("span");
      status.textContent = label;
      const sign = document.createElement("span");
      sign.setAttribute("aria-hidden", "true");
      sign.textContent = other ? "−" : mine ? "✓" : "+";
      button.append(status, sign);
      cell.append(button);
      tr.append(cell);
    });
    byId("grid").append(tr);
  });
  byId("review").hidden = !showingSchedule || !selected;
  byId("selection").textContent = selected ? selected.room.name + " · 12 月 9 日 · " + selected.period.label : "";
  byId("mine-count").textContent = own.size + " 条";
  const list = byId("records");
  list.replaceChildren();
  if (!own.size) {
    list.innerHTML = '<div class="empty"><strong>暂无预约</strong><p>到「今日空档」选择房间和时段，完成后可在这里查看。</p><button type="button" class="secondary" data-view="schedule">查看今日空档</button></div>';
  }
  for (const slot of slots.filter(slot => own.has(slot.id))) {
    const row = document.createElement("article");
    row.className = "booking";
    row.dataset.booking = slot.id;
    row.innerHTML = '<div><h3></h3><p></p></div><span class="mine-state">我已预约</span>';
    row.querySelector("h3").textContent = slot.room.name;
    row.querySelector("p").textContent = "12 月 9 日 · " + slot.period.label;
    list.append(row);
  }
}
function switchView(view) {
  currentView = view;
  selected = null;
  showMessage();
  render();
}
function updateFromOtherTab() {
  if (selected && readState().has(selected.id)) {
    selected = null;
    showMessage("该时段已被预约，请重新选择空档。");
  }
  render();
}
function withBookingLock(operation) {
  if (navigator.locks) return navigator.locks.request(prefix, operation);
  return operation();
}
function confirmBooking() {
  const choice = selected;
  if (!choice) return;
  withBookingLock(() => {
    if (choice !== selected) return;
    const own = readState();
    selected = null;
    if (choice.id === seed || own.has(choice.id)) {
      showMessage("该时段已被预约，请重新选择空档。");
    } else {
      saveSlot(choice.id);
      showMessage("预约成功：" + choice.room.name + "，12 月 9 日 " + choice.period.label + "。可前往「我的预约」查看。");
    }
    render();
    document.querySelector('nav [data-view="mine"]').focus();
  });
}
document.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (!button || button.disabled) return;
  if (button.dataset.view) return switchView(button.dataset.view);
  if (button.dataset.slot) {
    const slot = slots.find(item => item.id === button.dataset.slot);
    if (!slot || slot.id === seed || readState().has(slot.id)) return updateFromOtherTab();
    selected = slot;
    showMessage();
    render();
    byId("confirm").focus();
  }
  if (button.id === "confirm") confirmBooking();
  if (button.id === "back") {
    const previous = selected;
    selected = null;
    render();
    if (previous) document.querySelector('[data-slot="' + previous.id + '"]').focus();
  }
  if (button.id === "reset") withBookingLock(() => {
    clearBookings();
    switchView("schedule");
    showMessage("已恢复起始样例。");
  });
});
window.addEventListener("storage", event => {
  if (event.key === null || event.key.startsWith(prefix)) updateFromOtherTab();
});
render();

