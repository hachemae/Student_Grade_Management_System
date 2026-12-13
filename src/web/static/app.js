const state = {
  page: "dashboard",
  pinned: false,
  selectedStudentId: null,
  selectedSubjectId: null,
  selectedGradeId: null,
};

const sidebar = document.getElementById("sidebar");
const sidebarToggle = document.getElementById("sidebarToggle");
const sidebarSearch = document.getElementById("sidebarSearch");
const mainArea = document.getElementById("mainArea");
const modalBackdrop = document.getElementById("modalBackdrop");
const modalBox = document.getElementById("modalBox");

let leaveTimer = null;

function setSidebarExpanded(expanded) {
  sidebar.classList.toggle("expanded", expanded);
  const icon = sidebarToggle.querySelector("img");
  icon.src = expanded
    ? "/assets/icons/panel-left-close.svg"
    : "/assets/icons/panel-left-open.svg";
}

sidebarToggle.addEventListener("click", () => {
  const next = !sidebar.classList.contains("expanded");
  state.pinned = next;
  clearTimeout(leaveTimer);
  setSidebarExpanded(next);
});

sidebar.addEventListener("mouseenter", () => {
  clearTimeout(leaveTimer);
});

sidebar.addEventListener("mouseleave", () => {
  if (
    sidebar.classList.contains("expanded") &&
    !state.pinned &&
    document.activeElement !== sidebarSearch
  ) {
    leaveTimer = setTimeout(() => setSidebarExpanded(false), 150);
  }
});

sidebarSearch.addEventListener("input", () => {
  const q = sidebarSearch.value.trim().toLowerCase();
  document.querySelectorAll(".nav-item").forEach((btn) => {
    const label = btn.querySelector(".nav-label").textContent.toLowerCase();
    btn.style.display = !q || label.includes(q) ? "flex" : "none";
  });
});

document.querySelectorAll(".nav-item").forEach((btn) => {
  btn.addEventListener("click", () => {
    const isMobile = window.matchMedia("(max-width: 768px)").matches;
    if (isMobile) {
      state.pinned = false;
      setSidebarExpanded(false);
    } else if (!sidebar.classList.contains("expanded")) {
      state.pinned = false;
      setSidebarExpanded(true);
    }
    navigateTo(btn.dataset.page);
  });
});

document.getElementById("sidebarLevelCard").addEventListener("click", () => {
  if (window.matchMedia("(max-width: 768px)").matches) {
    setSidebarExpanded(false);
  }
  navigateTo("settings");
});

function navigateTo(page) {
  state.page = page;
  document.querySelectorAll(".nav-item").forEach((b) => {
    b.classList.toggle("active", b.dataset.page === page);
  });
  renderPage();
}

async function api(url, opts = {}) {
  const res = await fetch(url, {
    cache: "no-store",
    headers: { "Content-Type": "application/json" },
    ...opts,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || "Request failed");
  if (data && data.state) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(data.state));
    } catch (e) {
      console.warn("Backup write skipped:", e);
    }
  }
  return data;
}

function openModal(html) {
  modalBox.innerHTML = html;
  modalBackdrop.classList.add("open");
}

function closeModal() {
  modalBackdrop.classList.remove("open");
  modalBox.innerHTML = "";
}

modalBackdrop.addEventListener("click", (e) => {
  if (e.target === modalBackdrop) closeModal();
});

const STORAGE_KEY = "sgms_backup_v1";

async function ensureServerHydrated() {
  try {
    const srv = await api("/api/state");
    if (!srv.ephemeral) return;
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return;
    const saved = JSON.parse(raw);
    const hasSaved =
      (saved.students && saved.students.length) ||
      (saved.subjects && saved.subjects.length) ||
      (saved.grades && saved.grades.length);
    if (!hasSaved) return;

    const mismatch =
      srv.students.length !== (saved.students || []).length ||
      srv.subjects.length !== (saved.subjects || []).length ||
      srv.grades.length !== (saved.grades || []).length ||
      srv.active_config_name !== saved.active_config_name;

    if (mismatch) {
      await api("/api/state", {
        method: "POST",
        body: JSON.stringify({ ...saved, force: true }),
      });
    }
  } catch (e) {
    console.warn("State hydration skipped:", e);
  }
}

async function persistBackup(snapshot = null) {
  try {
    if (snapshot) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(snapshot));
      return;
    }
    const srv = await api("/api/state");
    localStorage.setItem(STORAGE_KEY, JSON.stringify(srv));
  } catch (e) {
    console.warn("Backup skipped:", e);
  }
}

async function syncLevelBadge() {
  const cfgs = await api("/api/settings");
  const active = cfgs.find((c) => c.is_active) || cfgs[0];
  if (active) {
    document.getElementById("sidebarLevelText").textContent = active.name;
  }
}

async function renderPage() {
  await ensureServerHydrated();
  await syncLevelBadge();
  if (state.page === "dashboard") return renderDashboard();
  if (state.page === "students") return renderStudents();
  if (state.page === "subjects") return renderSubjects();
  if (state.page === "grades") return renderGrades();
  if (state.page === "reports") return renderReports();
  if (state.page === "settings") return renderSettings();
}

/* ---------------- DASHBOARD ---------------- */
async function renderDashboard() {
  const d = await api("/api/dashboard");
  mainArea.innerHTML = `
    <div class="page-header">
      <div>
        <div class="page-title">Dashboard</div>
        <div class="page-subtitle">Overview of student enrollment, subjects, and academic performance</div>
      </div>
      <div class="header-actions">
        <button class="btn btn-secondary" id="dashRefresh">Refresh</button>
        <button class="btn btn-primary" id="dashAddStudent">Add Student</button>
      </div>
    </div>
    <div class="page-body">
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon-box" style="background:var(--blue-soft);color:var(--navy)">
            <img src="/assets/icons/users.svg" width="20" height="20" alt="" />
          </div>
          <div><div class="stat-label">Total Students</div><div class="stat-value">${d.total_students}</div></div>
        </div>
        <div class="stat-card">
          <div class="stat-icon-box" style="background:var(--blue-soft);color:var(--blue)">
            <img src="/assets/icons/book-open.svg" width="20" height="20" alt="" />
          </div>
          <div><div class="stat-label">Subjects</div><div class="stat-value">${d.total_subjects}</div></div>
        </div>
        <div class="stat-card">
          <div class="stat-icon-box" style="background:var(--success-soft);color:var(--success)">
            <img src="/assets/icons/graduation-cap.svg" width="20" height="20" alt="" />
          </div>
          <div><div class="stat-label">Passing Students</div><div class="stat-value">${d.passing_students}</div></div>
        </div>
        <div class="stat-card">
          <div class="stat-icon-box" style="background:var(--danger-soft);color:var(--danger)">
            <img src="/assets/icons/clipboard-list.svg" width="20" height="20" alt="" />
          </div>
          <div><div class="stat-label">Failing / Conditional</div><div class="stat-value">${d.failing_students}</div></div>
        </div>
      </div>

      <div class="two-col">
        <div class="surface-card">
          <div class="toolbar">
            <span class="section-title">Recent Student Records</span>
            <span class="toolbar-spacer"></span>
            <button class="btn btn-secondary" id="dashViewAll">View All Students</button>
          </div>
          ${
            d.recent_students.length === 0
              ? `<div class="empty-state"><h3>No Students Enrolled Yet</h3><p>Add your first student record to start tracking enrollment and grades.</p></div>`
              : `<div class="table-wrap"><table>
                  <thead><tr><th>Student ID</th><th>Full Name</th><th>Course</th><th>Year</th><th>Status</th></tr></thead>
                  <tbody>${d.recent_students.map((s) => `
                    <tr>
                      <td>${s.student_id_num}</td>
                      <td>${s.full_name}</td>
                      <td>${s.course}</td>
                      <td>${s.year_level || "—"}</td>
                      <td class="status-${s.status}">${s.status}</td>
                    </tr>`).join("")}
                  </tbody></table></div>`
          }
        </div>

        <div class="surface-card">
          <span class="section-title">Enrollment Breakdown</span>
          <div class="breakdown-row"><span><span class="dot" style="background:var(--success)"></span>Active</span><strong>${d.status_counts.ACTIVE}</strong></div>
          <div class="breakdown-row"><span><span class="dot" style="background:var(--text-muted)"></span>Inactive</span><strong>${d.status_counts.INACTIVE}</strong></div>
          <div class="breakdown-row"><span><span class="dot" style="background:var(--blue)"></span>Graduated</span><strong>${d.status_counts.GRADUATED}</strong></div>
          <div class="breakdown-row"><span><span class="dot" style="background:var(--danger)"></span>Withdrawn</span><strong>${d.status_counts.WITHDRAWN}</strong></div>

          <span class="section-title" style="margin-top:6px">Grade Highlights</span>
          <div class="muted">Class Average: <strong>${d.class_average || "—"}</strong></div>
          <div class="muted">Highest: <strong>${d.highest_grade ? `${d.highest_grade.value} (${d.highest_grade.student} • ${d.highest_grade.subject})` : "—"}</strong></div>
          <div class="muted">Lowest: <strong>${d.lowest_grade ? `${d.lowest_grade.value} (${d.lowest_grade.student} • ${d.lowest_grade.subject})` : "—"}</strong></div>

          <span class="section-title" style="margin-top:6px">Quick Actions</span>
          <button class="btn btn-secondary" id="quickSubj">Add Subject</button>
          <button class="btn btn-secondary" id="quickGrade">Enter Grade</button>
          <button class="btn btn-secondary" id="quickReports">View Reports & Rankings</button>
        </div>
      </div>
    </div>
  `;

  document.getElementById("dashRefresh").onclick = renderDashboard;
  document.getElementById("dashAddStudent").onclick = () => openStudentModal();
  document.getElementById("dashViewAll").onclick = () => navigateTo("students");
  document.getElementById("quickSubj").onclick = () => navigateTo("subjects");
  document.getElementById("quickGrade").onclick = () => navigateTo("grades");
  document.getElementById("quickReports").onclick = () => navigateTo("reports");
}

/* ---------------- STUDENTS ---------------- */
async function renderStudents() {
  const [students, subjects] = await Promise.all([api("/api/students"), api("/api/subjects")]);
  state.selectedStudentId = null;

  mainArea.innerHTML = `
    <div class="page-header">
      <div>
        <div class="page-title">Students</div>
        <div class="page-subtitle">Manage enrolled student records, academic programs, and status</div>
      </div>
      <div class="header-actions">
        <button class="btn btn-primary" id="btnAddStudent">Add Student</button>
      </div>
    </div>
    <div class="page-body">
      <div class="surface-card">
        <div class="toolbar">
          <input id="stuSearch" type="text" class="search-input" />
          <select id="stuStatusFilter">
            <option value="">All Statuses</option>
            <option value="ACTIVE">Active</option>
            <option value="INACTIVE">Inactive</option>
            <option value="GRADUATED">Graduated</option>
            <option value="WITHDRAWN">Withdrawn</option>
          </select>
          <span class="toolbar-spacer"></span>
          <button class="btn btn-secondary" id="btnEditStudent" disabled>Edit</button>
          <button class="btn btn-danger" id="btnDeleteStudent" disabled>Delete</button>
        </div>
        <div id="stuTableContainer"></div>
      </div>
    </div>
  `;

  function drawTable() {
    const q = document.getElementById("stuSearch").value.trim().toLowerCase();
    const st = document.getElementById("stuStatusFilter").value;
    const filtered = students.filter((s) => {
      const hay = `${s.student_id_num} ${s.last_name} ${s.first_name} ${s.course}`.toLowerCase();
      return (!q || hay.includes(q)) && (!st || s.status === st);
    });

    const container = document.getElementById("stuTableContainer");
    if (filtered.length === 0) {
      container.innerHTML = `<div class="empty-state"><h3>No Students Found</h3><p>Add your first student record to begin managing enrollment and grades.</p></div>`;
      return;
    }

    container.innerHTML = `<div class="table-wrap"><table>
      <thead><tr><th>Student ID</th><th>Last Name</th><th>First Name</th><th>Course</th><th>Year</th><th>Status</th></tr></thead>
      <tbody>${filtered.map((s) => `
        <tr data-id="${s.id}" class="${state.selectedStudentId === s.id ? "selected" : ""}">
          <td>${s.student_id_num}</td>
          <td>${s.last_name}</td>
          <td>${s.first_name}</td>
          <td>${s.course || "—"}</td>
          <td>${s.year_level || "—"}</td>
          <td class="status-${s.status}">${s.status}</td>
        </tr>`).join("")}
      </tbody></table></div>`;

    container.querySelectorAll("tbody tr").forEach((tr) => {
      tr.onclick = () => {
        state.selectedStudentId = Number(tr.dataset.id);
        document.getElementById("btnEditStudent").disabled = false;
        document.getElementById("btnDeleteStudent").disabled = false;
        drawTable();
      };
      tr.ondblclick = () => {
        const stu = students.find((x) => x.id === Number(tr.dataset.id));
        if (stu) openStudentModal(stu, subjects);
      };
    });
  }

  drawTable();
  document.getElementById("stuSearch").oninput = drawTable;
  document.getElementById("stuStatusFilter").onchange = drawTable;
  document.getElementById("btnAddStudent").onclick = () => openStudentModal(null, subjects);
  document.getElementById("btnEditStudent").onclick = () => {
    const stu = students.find((x) => x.id === state.selectedStudentId);
    if (stu) openStudentModal(stu, subjects);
  };
  document.getElementById("btnDeleteStudent").onclick = async () => {
    const stu = students.find((x) => x.id === state.selectedStudentId);
    if (!stu) return;
    if (!confirm(`Delete student ${stu.student_id_num} - ${stu.first_name} ${stu.last_name}?`)) return;
    await ensureServerHydrated();
    await api(`/api/students/${stu.id}`, { method: "DELETE" });
    renderStudents();
  };
}

async function openStudentModal(student = null, subjects = null) {
  if (!subjects) subjects = await api("/api/subjects");
  const regIds = new Set(student ? student.subject_ids || [] : []);

  openModal(`
    <div class="section-title">${student ? "Edit Student Record" : "Add New Student"}</div>
    <div id="stuErr" class="error-banner"></div>
    <div class="surface-card">
      <div class="form-grid">
        <label>Student ID:</label><input id="fStuId" type="text" value="${student ? student.student_id_num : ""}" />
        <label>First Name:</label><input id="fFirst" type="text" value="${student ? student.first_name : ""}" />
        <label>Last Name:</label><input id="fLast" type="text" value="${student ? student.last_name : ""}" />
        <label>Course / Program:</label><input id="fCourse" type="text" value="${student ? student.course : ""}" />
        <label>Year Level:</label><input id="fYear" type="number" min="0" max="6" value="${student && student.year_level ? student.year_level : 1}" />
        <label>Status:</label>
        <select id="fStatus">
          ${["ACTIVE", "INACTIVE", "GRADUATED", "WITHDRAWN"].map((st) =>
            `<option value="${st}" ${student && student.status === st ? "selected" : ""}>${st}</option>`
          ).join("")}
        </select>
      </div>
    </div>
    <div class="surface-card">
      <div class="section-title">Register Subjects</div>
      <div class="checklist" id="fSubjects">
        ${subjects.length === 0
          ? `<div class="muted">No subjects available yet. Add subjects in the Subjects tab.</div>`
          : subjects.map((sb) => `
            <label>
              <input type="checkbox" value="${sb.id}" ${regIds.has(sb.id) ? "checked" : ""} />
              <span>${sb.code} — ${sb.name} (${sb.credits.toFixed(1)} units)</span>
            </label>`).join("")}
      </div>
    </div>
    <div class="modal-actions">
      <button class="btn btn-secondary" id="mCancel">Cancel</button>
      <button class="btn btn-primary" id="mSave">Save Student</button>
    </div>
  `);

  document.getElementById("mCancel").onclick = closeModal;
  document.getElementById("mSave").onclick = async () => {
    const err = document.getElementById("stuErr");
    const subject_ids = Array.from(document.querySelectorAll("#fSubjects input:checked")).map((c) => Number(c.value));
    const payload = {
      student_id_num: document.getElementById("fStuId").value.trim(),
      first_name: document.getElementById("fFirst").value.trim(),
      last_name: document.getElementById("fLast").value.trim(),
      course: document.getElementById("fCourse").value.trim(),
      year_level: Number(document.getElementById("fYear").value) || null,
      status: document.getElementById("fStatus").value,
      subject_ids,
    };
    try {
      await ensureServerHydrated();
      if (student) {
        await api(`/api/students/${student.id}`, { method: "PUT", body: JSON.stringify(payload) });
      } else {
        await api("/api/students", { method: "POST", body: JSON.stringify(payload) });
      }
      closeModal();
      renderPage();
    } catch (e) {
      err.textContent = e.message;
      err.classList.add("visible");
    }
  };
}

/* ---------------- SUBJECTS ---------------- */
async function renderSubjects() {
  const subjects = await api("/api/subjects");
  state.selectedSubjectId = null;

  mainArea.innerHTML = `
    <div class="page-header">
      <div>
        <div class="page-title">Subjects</div>
        <div class="page-subtitle">Configure academic courses, subject codes, and credit units</div>
      </div>
      <div class="header-actions">
        <button class="btn btn-primary" id="btnAddSubj">Add Subject</button>
      </div>
    </div>
    <div class="page-body">
      <div class="surface-card">
        <div class="toolbar">
          <input id="subjSearch" type="text" class="search-input" />
          <span class="toolbar-spacer"></span>
          <button class="btn btn-secondary" id="btnEditSubj" disabled>Edit</button>
          <button class="btn btn-danger" id="btnDelSubj" disabled>Delete</button>
        </div>
        <div id="subjTableWrap"></div>
      </div>
    </div>
  `;

  function draw() {
    const q = document.getElementById("subjSearch").value.trim().toLowerCase();
    const filtered = subjects.filter((s) => !q || `${s.code} ${s.name}`.toLowerCase().includes(q));
    const wrap = document.getElementById("subjTableWrap");
    if (filtered.length === 0) {
      wrap.innerHTML = `<div class="empty-state"><h3>No Subjects Configured</h3><p>Add your first subject to start recording student grades and calculating GWA.</p></div>`;
      return;
    }
    wrap.innerHTML = `<div class="table-wrap"><table>
      <thead><tr><th>Code</th><th>Subject Name</th><th>Credits</th></tr></thead>
      <tbody>${filtered.map((s) => `
        <tr data-id="${s.id}" class="${state.selectedSubjectId === s.id ? "selected" : ""}">
          <td>${s.code}</td><td>${s.name}</td><td>${s.credits.toFixed(1)}</td>
        </tr>`).join("")}
      </tbody></table></div>`;
    wrap.querySelectorAll("tbody tr").forEach((tr) => {
      tr.onclick = () => {
        state.selectedSubjectId = Number(tr.dataset.id);
        document.getElementById("btnEditSubj").disabled = false;
        document.getElementById("btnDelSubj").disabled = false;
        draw();
      };
    });
  }

  draw();
  document.getElementById("subjSearch").oninput = draw;
  document.getElementById("btnAddSubj").onclick = () => openSubjectModal();
  document.getElementById("btnEditSubj").onclick = () => {
    const s = subjects.find((x) => x.id === state.selectedSubjectId);
    if (s) openSubjectModal(s);
  };
  document.getElementById("btnDelSubj").onclick = async () => {
    const s = subjects.find((x) => x.id === state.selectedSubjectId);
    if (!s || !confirm(`Delete subject ${s.code} - ${s.name}?`)) return;
    await ensureServerHydrated();
    await api(`/api/subjects/${s.id}`, { method: "DELETE" });
    renderSubjects();
  };
}

function openSubjectModal(subj = null) {
  openModal(`
    <div class="section-title">${subj ? "Edit Subject" : "Add New Subject"}</div>
    <div id="subjErr" class="error-banner"></div>
    <div class="surface-card">
      <div class="form-grid">
        <label>Subject Code:</label><input id="fSubjCode" type="text" value="${subj ? subj.code : ""}" />
        <label>Subject Name:</label><input id="fSubjName" type="text" value="${subj ? subj.name : ""}" />
        <label>Credit Units:</label><input id="fSubjCredits" type="number" step="0.5" min="0.5" max="10" value="${subj ? subj.credits : 3.0}" />
      </div>
    </div>
    <div class="modal-actions">
      <button class="btn btn-secondary" id="mCancel">Cancel</button>
      <button class="btn btn-primary" id="mSave">Save Subject</button>
    </div>
  `);
  document.getElementById("mCancel").onclick = closeModal;
  document.getElementById("mSave").onclick = async () => {
    const err = document.getElementById("subjErr");
    const payload = {
      code: document.getElementById("fSubjCode").value.trim(),
      name: document.getElementById("fSubjName").value.trim(),
      credits: document.getElementById("fSubjCredits").value,
    };
    try {
      await ensureServerHydrated();
      if (subj) await api(`/api/subjects/${subj.id}`, { method: "PUT", body: JSON.stringify(payload) });
      else await api("/api/subjects", { method: "POST", body: JSON.stringify(payload) });
      closeModal();
      renderSubjects();
    } catch (e) {
      err.textContent = e.message;
      err.classList.add("visible");
    }
  };
}

/* ---------------- GRADES ---------------- */
async function renderGrades() {
  const [gradeData, students, subjects] = await Promise.all([
    api("/api/grades"),
    api("/api/students"),
    api("/api/subjects"),
  ]);
  const grades = gradeData.grades;
  const cfg = gradeData.config;
  state.selectedGradeId = null;

  mainArea.innerHTML = `
    <div class="page-header">
      <div>
        <div class="page-title">Grade Management</div>
        <div class="page-subtitle">Enter and manage student subject grades (${cfg.name})</div>
      </div>
      <div class="header-actions">
        <button class="btn btn-primary" id="btnAddGrade">Enter Grade</button>
      </div>
    </div>
    <div class="page-body">
      <div class="surface-card">
        <div class="toolbar">
          <input id="gradeSearch" type="text" class="search-input" />
          <select id="gradeSubjFilter">
            <option value="">All Subjects</option>
            ${subjects.map((s) => `<option value="${s.code}">${s.code} — ${s.name}</option>`).join("")}
          </select>
          <span class="toolbar-spacer"></span>
          <button class="btn btn-secondary" id="btnEditGrade" disabled>Edit</button>
          <button class="btn btn-danger" id="btnDelGrade" disabled>Delete</button>
        </div>
        <div id="gradeTableWrap"></div>
      </div>
    </div>
  `;

  function draw() {
    const q = document.getElementById("gradeSearch").value.trim().toLowerCase();
    const sc = document.getElementById("gradeSubjFilter").value;
    const filtered = grades.filter((g) => {
      const hay = `${g.student_id_num} ${g.student_name} ${g.subject_code} ${g.subject_name}`.toLowerCase();
      return (!q || hay.includes(q)) && (!sc || g.subject_code === sc);
    });
    const wrap = document.getElementById("gradeTableWrap");
    if (filtered.length === 0) {
      wrap.innerHTML = `<div class="empty-state"><h3>No Grades Recorded</h3><p>Record grades for enrolled students and subjects to evaluate academic performance.</p></div>`;
      return;
    }
    wrap.innerHTML = `<div class="table-wrap"><table>
      <thead><tr><th>Student ID</th><th>Student Name</th><th>Subject</th><th>Credits</th><th>Grade</th><th>Remarks</th><th>Status</th></tr></thead>
      <tbody>${filtered.map((g) => `
        <tr data-id="${g.id}" class="${state.selectedGradeId === g.id ? "selected" : ""}">
          <td>${g.student_id_num}</td><td>${g.student_name}</td><td>${g.subject_code} — ${g.subject_name}</td>
          <td>${g.credits.toFixed(1)}</td><td>${g.grade_value}</td><td>${g.remarks}</td>
          <td class="status-${g.status}">${g.status}</td>
        </tr>`).join("")}
      </tbody></table></div>`;
    wrap.querySelectorAll("tbody tr").forEach((tr) => {
      tr.onclick = () => {
        state.selectedGradeId = Number(tr.dataset.id);
        document.getElementById("btnEditGrade").disabled = false;
        document.getElementById("btnDelGrade").disabled = false;
        draw();
      };
    });
  }

  draw();
  document.getElementById("gradeSearch").oninput = draw;
  document.getElementById("gradeSubjFilter").onchange = draw;
  document.getElementById("btnAddGrade").onclick = () => openGradeModal(students, subjects, cfg);
  document.getElementById("btnEditGrade").onclick = () => {
    const g = grades.find((x) => x.id === state.selectedGradeId);
    if (g) openGradeModal(students, subjects, cfg, g);
  };
  document.getElementById("btnDelGrade").onclick = async () => {
    const g = grades.find((x) => x.id === state.selectedGradeId);
    if (!g || !confirm(`Delete grade ${g.grade_value} for ${g.student_name} in ${g.subject_code}?`)) return;
    await ensureServerHydrated();
    await api(`/api/grades/${g.id}`, { method: "DELETE" });
    renderGrades();
  };
}

function openGradeModal(students, subjects, cfg, existing = null) {
  if (!students.length || !subjects.length) {
    alert("Please add at least one student and one subject before entering grades.");
    return;
  }
  openModal(`
    <div class="section-title">${existing ? "Edit Recorded Grade" : "Record Student Grade"}</div>
    <div class="muted">${cfg.name} (Range: ${cfg.min_grade} – ${cfg.max_grade}, Passing: ${cfg.passing_grade})</div>
    <div id="gradeErr" class="error-banner"></div>
    <div class="surface-card">
      <div class="form-grid">
        <label>Student:</label>
        <select id="gStu" ${existing ? "disabled" : ""}>
          ${students.map((s) => `<option value="${s.id}" ${existing && existing.student_id === s.id ? "selected" : ""}>${s.student_id_num} — ${s.last_name}, ${s.first_name}</option>`).join("")}
        </select>
        <label>Subject:</label>
        <select id="gSubj" ${existing ? "disabled" : ""}>
          ${subjects.map((sb) => `<option value="${sb.id}" ${existing && existing.subject_id === sb.id ? "selected" : ""}>${sb.code} — ${sb.name}</option>`).join("")}
        </select>
        <label>Grade Value:</label>
        <input id="gVal" type="number" step="${cfg.grade_increment}" min="${cfg.min_grade}" max="${cfg.max_grade}" value="${existing ? existing.grade_value : cfg.passing_grade}" />
        <label>Equivalent:</label>
        <div id="gRemark" class="muted"></div>
        <label>Notes:</label>
        <input id="gNotes" type="text" value="${existing ? existing.notes : ""}" />
      </div>
    </div>
    <div class="modal-actions">
      <button class="btn btn-secondary" id="mCancel">Cancel</button>
      <button class="btn btn-primary" id="mSave">Save Grade</button>
    </div>
  `);

  const valInput = document.getElementById("gVal");
  async function updateRemark() {
    const r = await api(`/api/grade-remarks?value=${encodeURIComponent(valInput.value)}`);
    document.getElementById("gRemark").textContent = r.remark;
  }
  valInput.oninput = updateRemark;
  updateRemark();

  document.getElementById("mCancel").onclick = closeModal;
  document.getElementById("mSave").onclick = async () => {
    const err = document.getElementById("gradeErr");
    try {
      await ensureServerHydrated();
      await api("/api/grades", {
        method: "POST",
        body: JSON.stringify({
          student_id: Number(document.getElementById("gStu").value),
          subject_id: Number(document.getElementById("gSubj").value),
          grade_value: valInput.value,
          notes: document.getElementById("gNotes").value.trim(),
        }),
      });
      closeModal();
      renderGrades();
    } catch (e) {
      err.textContent = e.message;
      err.classList.add("visible");
    }
  };
}

/* ---------------- REPORTS ---------------- */
async function renderReports() {
  const data = await api("/api/reports");
  const a = data.analytics;
  mainArea.innerHTML = `
    <div class="page-header">
      <div>
        <div class="page-title">Academic Records & Reports</div>
        <div class="page-subtitle">Class averages, highest & lowest grades, GWA calculations, and rankings</div>
      </div>
      <div class="header-actions">
        <a class="btn btn-primary" href="/api/reports/export" style="text-decoration:none">Export CSV</a>
      </div>
    </div>
    <div class="page-body">
      <div class="stats-grid">
        <div class="stat-card">
          <div><div class="stat-label">Class Average</div><div class="stat-value">${a.class_average || "—"}</div><div class="stat-sub">${a.total_grades ? `Across ${a.total_grades} grade(s)` : "No grades recorded"}</div></div>
        </div>
        <div class="stat-card">
          <div><div class="stat-label">Highest Grade</div><div class="stat-value">${a.highest_grade ? a.highest_grade.value : "—"}</div><div class="stat-sub">${a.highest_grade ? `${a.highest_grade.student} • ${a.highest_grade.subject}` : ""}</div></div>
        </div>
        <div class="stat-card">
          <div><div class="stat-label">Lowest Grade</div><div class="stat-value">${a.lowest_grade ? a.lowest_grade.value : "—"}</div><div class="stat-sub">${a.lowest_grade ? `${a.lowest_grade.student} • ${a.lowest_grade.subject}` : ""}</div></div>
        </div>
        <div class="stat-card">
          <div><div class="stat-label">Passing / Failing</div><div class="stat-value">${a.passing_students} / ${a.failing_students}</div><div class="stat-sub">Passing / Failing students</div></div>
        </div>
      </div>

      <div class="surface-card">
        ${
          data.summaries.length === 0
            ? `<div class="empty-state"><h3>No Academic Records Yet</h3><p>Add students, configure subjects, and record grades to generate GWA rankings and reports.</p></div>`
            : `<div class="table-wrap"><table>
                <thead><tr><th>Rank</th><th>Student ID</th><th>Student Name</th><th>Course</th><th>Subjects</th><th>Total Credits</th><th>GWA</th><th>Remarks</th><th>Academic Status</th></tr></thead>
                <tbody>${data.summaries.map((s) => `
                  <tr>
                    <td>${s.rank || "—"}</td><td>${s.student_id_num}</td><td>${s.student_name}</td>
                    <td>${s.course}</td><td>${s.subjects_count}</td><td>${s.total_credits}</td>
                    <td>${s.gwa || "—"}</td><td>${s.remarks}</td>
                    <td class="status-${s.status}">${s.status}</td>
                  </tr>`).join("")}
                </tbody></table></div>`
        }
      </div>
    </div>
  `;
}

/* ---------------- SETTINGS ---------------- */
async function renderSettings() {
  const configs = await api("/api/settings");
  const active = configs.find((c) => c.is_active) || configs[0];
  const isCollege = active.grading_mode === "COLLEGE_NUMERICAL";

  const scaleRows = isCollege
    ? [
        ["1.00", "97% – 100%", "Excellent"],
        ["1.25", "94% – 96%", "Very Good / Superior"],
        ["1.50", "91% – 93%", "Very Good"],
        ["1.75", "88% – 90%", "Good"],
        ["2.00", "85% – 87%", "Good / Very Satisfactory"],
        ["2.25", "82% – 84%", "Satisfactory"],
        ["2.50", "79% – 81%", "Satisfactory / Fair"],
        ["2.75", "76% – 78%", "Fair"],
        ["3.00", "75%", "Passed (Lowest passing grade)"],
        ["4.00", "70% – 74%", "Conditional (Requires removal exam)"],
        ["5.00", "Below 70% / 75%", "Failed (Flat 5)"],
      ]
    : [
        ["90 – 100", "90% – 100%", "Outstanding"],
        ["85 – 89", "85% – 89%", "Very Satisfactory"],
        ["80 – 84", "80% – 84%", "Satisfactory"],
        ["75 – 79", "75% – 79%", "Passed"],
        ["Below 75", "< 75%", "Failed"],
      ];

  mainArea.innerHTML = `
    <div class="page-header">
      <div>
        <div class="page-title">Settings</div>
        <div class="page-subtitle">Select your education level to automatically switch the active grading system</div>
      </div>
    </div>
    <div class="page-body">
      <div class="two-col-equal">
        <div class="surface-card">
          <div class="section-title">Education Level & Grading System</div>
          <div class="muted">Changing the education level automatically updates grade entry bounds, pass/fail rules, GWA calculations, and reports.</div>
          <div class="form-grid">
            <label>Education Level:</label>
            <select id="setLevel">
              ${configs.map((c) => `<option value="${c.id}" ${c.is_active ? "selected" : ""}>${c.name}</option>`).join("")}
            </select>
            <label>Scale Range:</label>
            <div class="muted">${active.min_grade} to ${active.max_grade}</div>
            <label>Passing Threshold:</label>
            <input id="setPassing" type="number" step="${active.grade_increment}" min="${active.min_grade}" max="${active.max_grade}" value="${active.passing_grade}" />
            ${isCollege ? `<label>Conditional Threshold:</label><input id="setCond" type="number" step="${active.grade_increment}" min="${active.min_grade}" max="${active.max_grade}" value="${active.conditional_grade ?? 4.00}" />` : ""}
          </div>
          <div class="modal-actions">
            <button class="btn btn-primary" id="btnSaveThresholds">Save Thresholds</button>
          </div>
        </div>

        <div class="surface-card">
          <div class="section-title">${isCollege ? "College Numerical Grade Equivalents" : `${active.name} Scale`}</div>
          <div class="table-wrap"><table>
            <thead><tr><th>Grade</th><th>Percentage Equivalent</th><th>Description</th></tr></thead>
            <tbody>${scaleRows.map(([g, p, d]) => `<tr><td>${g}</td><td>${p}</td><td>${d}</td></tr>`).join("")}</tbody>
          </table></div>
        </div>
      </div>
    </div>
  `;

  document.getElementById("setLevel").onchange = async (e) => {
    await ensureServerHydrated();
    await api("/api/settings/activate", {
      method: "POST",
      body: JSON.stringify({ config_id: Number(e.target.value) }),
    });
    renderSettings();
    syncLevelBadge();
  };

  document.getElementById("btnSaveThresholds").onclick = async () => {
    const payload = {
      config_id: Number(document.getElementById("setLevel").value),
      passing_grade: document.getElementById("setPassing").value,
      conditional_grade: isCollege ? document.getElementById("setCond").value : null,
    };
    await ensureServerHydrated();
    await api("/api/settings/thresholds", { method: "POST", body: JSON.stringify(payload) });
    alert("Thresholds saved.");
    renderSettings();
  };
}

renderPage();
