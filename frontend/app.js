const state = {
  pets: [],
  selectedPet: null,
};

const labelMap = {
  food: { normal: "正常", less: "变少", none: "明显不吃" },
  water: { normal: "正常", more: "变多", less: "变少", unknown: "不确定" },
  urine_size: { normal: "正常", small: "变小", none: "没看到尿团", unknown: "不确定" },
  energy: { normal: "正常", low: "安静很多", hiding: "躲藏", irritable: "异常烦躁" },
  vomit: { none: "无", once: "1 次", many: "多次" },
};

const today = new Date();
document.querySelector('[name="record_date"]').value = today.toISOString().slice(0, 10);
const todayKey = today.toISOString().slice(0, 10);
const reminderKey = `petSignalReminderDone:${todayKey}`;
const dismissedKey = `petSignalReminderDismissed:${todayKey}`;

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "请求失败");
  return data;
}

function formData(form) {
  return Object.fromEntries(new FormData(form).entries());
}

function setRiskBadge(risk) {
  const badge = document.getElementById("riskBadge");
  const level = risk?.risk_level || "green";
  badge.className = `risk risk-${level}`;
  badge.textContent = risk?.risk_label || "绿色";
}

function setReportMeta(record) {
  const meta = document.getElementById("reportMeta");
  if (!record) {
    meta.textContent = "等待今日问卷提交";
    meta.className = "report-meta";
    return;
  }
  meta.textContent = `报告已生成 · ${record.risk?.risk_type || "健康观察"} · ${record.record_date}`;
  meta.className = "report-meta report-meta-ready";
}

function setAiThinking(active) {
  const button = document.querySelector('#recordForm button[type="submit"]');
  if (!button) return;
  button.disabled = active;
  button.textContent = active ? "正在整理今天的观察..." : "提交并生成今日报告";
  document.getElementById("reportMeta").textContent = active
    ? "正在读取问卷，生成今日报告"
    : "等待今日问卷提交";
}

function openDailyReminder() {
  const hasDone = localStorage.getItem(reminderKey) === "1";
  const dismissed = sessionStorage.getItem(dismissedKey) === "1";
  if (!hasDone && !dismissed) {
    document.getElementById("dailyReminder").classList.remove("hidden");
  }
}

function closeDailyReminder() {
  document.getElementById("dailyReminder").classList.add("hidden");
}

function openQuestionnaire() {
  closeDailyReminder();
  document.getElementById("questionnairePage").classList.remove("hidden");
  document.querySelector(".shell").classList.add("app-hidden");
  const first = document.querySelector("#recordForm select");
  if (first) first.focus({ preventScroll: true });
}

function closeQuestionnaire() {
  document.getElementById("questionnairePage").classList.add("hidden");
  document.querySelector(".shell").classList.remove("app-hidden");
}

function renderPets() {
  const box = document.getElementById("petList");
  if (!state.pets.length) {
    box.className = "list-empty";
    box.textContent = "暂无宠物档案";
    return;
  }
  box.className = "";
  box.innerHTML = state.pets
    .map(
      (pet) => `
        <div class="pet-item">
          <div>
            <strong>${pet.name}</strong>
            <span>${pet.age || "年龄未填"} · ${pet.sex || "性别未填"} · 日常猫砂盆 ${pet.normal_litter_count || 3} 次</span>
          </div>
          <div class="pet-actions">
            <button class="ghost" data-pet-id="${pet.id}">选择</button>
            <button class="danger" data-delete-pet-id="${pet.id}" title="删除宠物档案">删除</button>
          </div>
        </div>
      `,
    )
    .join("");

  box.querySelectorAll("[data-pet-id]").forEach((button) => {
    button.addEventListener("click", () => selectPet(Number(button.dataset.petId)));
  });
  box.querySelectorAll("[data-delete-pet-id]").forEach((button) => {
    button.addEventListener("click", () => deletePet(Number(button.dataset.deletePetId)));
  });
}

async function loadPets() {
  const data = await api("/api/pets");
  state.pets = data.pets;
  renderPets();
  if (!state.selectedPet && state.pets[0]) selectPet(state.pets[0].id);
}

async function selectPet(id) {
  state.selectedPet = state.pets.find((pet) => pet.id === id);
  document.getElementById("selectedPetBadge").textContent = state.selectedPet
    ? `当前：${state.selectedPet.name}`
    : "未选择宠物";
  await loadRecords();
}

async function deletePet(id) {
  const pet = state.pets.find((item) => item.id === id);
  if (!pet) return;
  const confirmed = confirm(`确定删除「${pet.name}」的档案和所有打卡记录吗？这个操作不能撤销。`);
  if (!confirmed) return;
  await api(`/api/pets/${id}`, { method: "DELETE" });
  if (state.selectedPet?.id === id) {
    state.selectedPet = null;
    document.getElementById("selectedPetBadge").textContent = "未选择宠物";
    document.getElementById("dailyReport").textContent = "选择宠物并提交每日打卡后，这里会显示早筛日报。";
    document.getElementById("doctorReport").textContent = "这里会生成适合复制给宠物医生的结构化摘要。";
    setRiskBadge({ risk_level: "green", risk_label: "绿色" });
    setReportMeta(null);
  }
  await loadPets();
  if (!state.selectedPet && state.pets[0]) {
    await selectPet(state.pets[0].id);
  } else if (!state.pets.length) {
    await loadRecords();
  }
}

async function loadRecords() {
  const box = document.getElementById("records");
  if (!state.selectedPet) {
    box.textContent = "选择宠物后显示最近打卡记录。";
    return;
  }
  const data = await api(`/api/records?pet_id=${state.selectedPet.id}`);
  if (!data.records.length) {
    box.textContent = "还没有记录。提交一次每日打卡后，这里会显示历史。";
    return;
  }
  box.innerHTML = data.records
    .map((record) => {
      const risk = record.risk || {};
      return `
        <div class="record-item">
          <strong>${record.record_date}</strong>
          <p>
            猫砂盆 ${record.litter_count} 次 · 尿团${labelMap.urine_size[record.urine_size] || record.urine_size} ·
            进食${labelMap.food[record.food] || record.food} · 精神${labelMap.energy[record.energy] || record.energy}
          </p>
          <span class="risk risk-${risk.risk_level || "green"}">${risk.risk_label || "绿色"}</span>
        </div>
      `;
    })
    .join("");
}

document.getElementById("petForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = formData(event.currentTarget);
  data.species = "cat";
  await api("/api/pets", { method: "POST", body: JSON.stringify(data) });
  event.currentTarget.reset();
  event.currentTarget.normal_litter_count.value = 3;
  await loadPets();
});

document.getElementById("recordForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!state.selectedPet) {
    alert("请先选择或创建一个宠物档案。");
    return;
  }
  const data = formData(event.currentTarget);
  data.pet_id = state.selectedPet.id;
  setAiThinking(true);
  const result = await api("/api/records", {
    method: "POST",
    body: JSON.stringify(data),
  }).finally(() => setAiThinking(false));
  const record = result.record;
  localStorage.setItem(reminderKey, "1");
  closeQuestionnaire();
  setRiskBadge(record.risk);
  setReportMeta(record);
  document.getElementById("dailyReport").textContent = record.daily_report;
  document.getElementById("doctorReport").textContent = record.doctor_report;
  await loadRecords();
  document.getElementById("dailyReport").scrollIntoView({ behavior: "smooth", block: "start" });
});

document.getElementById("refreshPets").addEventListener("click", loadPets);
document.getElementById("fillNow").addEventListener("click", openQuestionnaire);
document.getElementById("openQuestionnaire").addEventListener("click", openQuestionnaire);
document.getElementById("closeQuestionnaire").addEventListener("click", closeQuestionnaire);
document.getElementById("cancelQuestionnaire").addEventListener("click", closeQuestionnaire);
document.getElementById("alreadyFilledToday").addEventListener("click", () => {
  localStorage.setItem(reminderKey, "1");
  closeDailyReminder();
});
document.getElementById("remindLater").addEventListener("click", () => {
  sessionStorage.setItem(dismissedKey, "1");
  closeDailyReminder();
});

document.getElementById("copyDoctorReport").addEventListener("click", async () => {
  const text = document.getElementById("doctorReport").textContent;
  await navigator.clipboard.writeText(text);
  alert("问诊报告已复制。");
});

loadPets().catch((error) => {
  document.getElementById("records").textContent = `启动失败：${error.message}`;
});
openDailyReminder();
