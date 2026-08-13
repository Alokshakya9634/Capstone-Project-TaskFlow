const API_BASE = 'http://127.0.0.1:8000';

let currentUser = JSON.parse(localStorage.getItem('taskflow_user')) || null;
let currentProjectId = null;
let tasksCache = [];

// DOM Elements
const authModal = document.getElementById('authModal');
const loginForm = document.getElementById('loginForm');
const registerForm = document.getElementById('registerForm');
const tabLogin = document.getElementById('tabLogin');
const tabRegister = document.getElementById('tabRegister');
const logoutBtn = document.getElementById('logoutBtn');
const userGreeting = document.getElementById('userGreeting');

const projectSelect = document.getElementById('projectSelect');
const newProjectBtn = document.getElementById('newProjectBtn');
const addTaskForm = document.getElementById('addTaskForm');
const quickAddForm = document.getElementById('quickAddForm');
const taskListContainer = document.getElementById('taskListContainer');
const titleError = document.getElementById('titleError');

const sortPriorityBtn = document.getElementById('sortPriorityBtn');
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');

// Initialize Application
document.addEventListener('DOMContentLoaded', () => {
  setupEventListeners();
  checkAuthStatus();
});

function setupEventListeners() {
  // Auth Tabs
  tabLogin.addEventListener('click', () => {
    tabLogin.classList.add('active');
    tabRegister.classList.remove('active');
    loginForm.classList.remove('hidden');
    registerForm.classList.add('hidden');
  });

  tabRegister.addEventListener('click', () => {
    tabRegister.classList.add('active');
    tabLogin.classList.remove('active');
    registerForm.classList.remove('hidden');
    loginForm.classList.add('hidden');
  });

  // Auth Submissions
  loginForm.addEventListener('submit', handleLogin);
  registerForm.addEventListener('submit', handleRegister);
  logoutBtn.addEventListener('click', handleLogout);

  // Project Handling
  projectSelect.addEventListener('change', (e) => {
    currentProjectId = parseInt(e.target.value);
    if (currentProjectId) loadTasksForProject(currentProjectId);
  });

  addTaskForm.addEventListener('submit', handleAddTask);

  newProjectBtn.addEventListener('click', handleCreateProject);

  // Add Task Forms
  addTaskForm.addEventListener('submit', handleAddTask);
  quickAddForm.addEventListener('submit', handleQuickAddTask);

  // Sorting and Searching
  sortPriorityBtn.addEventListener('click', handleSortPriority);
  searchBtn.addEventListener('click', handleSearchTask);
}

// Authentication Handlers
function checkAuthStatus() {
  if (currentUser) {
    authModal.classList.add('hidden');
    userGreeting.textContent = `Hi, ${currentUser.name}`;
    logoutBtn.classList.remove('hidden');
    loadProjects();
  } else {
    authModal.classList.remove('hidden');
  }
}

async function handleLogin(e) {
  e.preventDefault();
  const email = document.getElementById('loginEmail').value;
  const password = document.getElementById('loginPassword').value;

  try {
    const res = await fetch(`${API_BASE}/users/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });

    if (!res.ok) throw new Error('Invalid email or password');
    const user = await res.json();
    currentUser = user;
    localStorage.setItem('taskflow_user', JSON.stringify(user));
    checkAuthStatus();
  } catch (err) {
    const errDiv = document.getElementById('authError');
    errDiv.textContent = err.message;
    errDiv.classList.remove('hidden');
  }
}

async function handleRegister(e) {
  e.preventDefault();
  const name = document.getElementById('regName').value;
  const email = document.getElementById('regEmail').value;
  const password = document.getElementById('regPassword').value;

  try {
    const res = await fetch(`${API_BASE}/users/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, email, password })
    });

    if (!res.ok) throw new Error('Registration failed');
    const user = await res.json();
    currentUser = user;
    localStorage.setItem('taskflow_user', JSON.stringify(user));
    checkAuthStatus();
  } catch (err) {
    const errDiv = document.getElementById('regError');
    errDiv.textContent = err.message;
    errDiv.classList.remove('hidden');
  }
}

function handleLogout() {
  localStorage.removeItem('taskflow_user');
  currentUser = null;
  location.reload();
}

// Projects Logic
async function loadProjects() {
  try {
    let res = await fetch(`${API_BASE}/projects?owner_id=${currentUser.id}`);
    let projects = await res.json();

    if (projects.length === 0) {
      // Auto-create default project for new user
      const createRes = await fetch(`${API_BASE}/projects`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: 'Dark Store Ops - Core', owner_id: currentUser.id })
      });
      const newProj = await createRes.json();
      projects = [newProj];
    }

    projectSelect.innerHTML = '';
    projects.forEach(p => {
      const opt = document.createElement('option');
      opt.value = p.id;
      opt.textContent = p.title;
      projectSelect.appendChild(opt);
    });

    currentProjectId = projects[0].id;
    loadTasksForProject(currentProjectId);
    loadProjectStats();
  } catch (err) {
    console.error('Error loading projects:', err);
  }
}

async function handleCreateProject() {
  const title = prompt('Enter new project title:');
  if (!title || !title.trim()) return;

  try {
    const res = await fetch(`${API_BASE}/projects`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: title.trim(), owner_id: currentUser.id })
    });
    if (res.ok) loadProjects();
  } catch (err) {
    console.error('Error creating project:', err);
  }
}

async function loadProjectStats() {
  try {
    const res = await fetch(`${API_BASE}/projects/stats`);
    const stats = await res.json();
    const currentStat = stats.find(s => s.project_id === currentProjectId);

    if (currentStat) {
      document.getElementById('statTotal').textContent = currentStat.total_tasks;
      document.getElementById('statTodo').textContent = currentStat.todo_count;
      document.getElementById('statInProg').textContent = currentStat.in_progress_count;
      document.getElementById('statDone').textContent = currentStat.completed_count;
    }
  } catch (err) {
    console.error('Error fetching stats:', err);
  }
}

// Tasks Core Logic with LocalStorage Caching & DOM Safety
async function loadTasksForProject(projectId) {
  const cacheKey = `taskflow_cached_tasks_${projectId}`;
  const cachedData = localStorage.getItem(cacheKey);

  if (cachedData) {
    tasksCache = JSON.parse(cachedData);
    renderTaskList(tasksCache);
  }

  try {
    const res = await fetch(`${API_BASE}/tasks?project_id=${projectId}`);
    if (res.ok) {
      const tasks = await res.json();
      tasksCache = tasks;
      localStorage.setItem(cacheKey, JSON.stringify(tasks));
      renderTaskList(tasks);
      loadProjectStats();
    }
  } catch (err) {
    console.error('Fetch error, keeping cached data:', err);
  }
}

function renderTaskList(tasks) {
  taskListContainer.innerHTML = '';

  if (tasks.length === 0) {
    const emptyState = document.createElement('div');
    emptyState.style.padding = '2rem';
    emptyState.style.textAlign = 'center';
    emptyState.style.color = '#94a3b8';
    emptyState.textContent = 'No tasks in this project yet.';
    taskListContainer.appendChild(emptyState);
    return;
  }

  tasks.forEach(task => {
    const item = document.createElement('div');
    item.className = `task-item priority-${task.priority}`;

    const contentDiv = document.createElement('div');
    
    const titleElem = document.createElement('h4');
    titleElem.textContent = task.title; // Safe textContent insertion

    const metaDiv = document.createElement('div');
    metaDiv.className = 'task-meta';

    const prioSpan = document.createElement('span');
    prioSpan.textContent = `Priority: ${task.priority}`;

    const dueSpan = document.createElement('span');
    dueSpan.textContent = `Due: ${task.due_date || 'N/A'}`;

    const statusSpan = document.createElement('span');
    statusSpan.textContent = `Status: ${task.status}`;

    metaDiv.appendChild(prioSpan);
    metaDiv.appendChild(dueSpan);
    metaDiv.appendChild(statusSpan);

    contentDiv.appendChild(titleElem);
    contentDiv.appendChild(metaDiv);

    // Actions
    const actionDiv = document.createElement('div');
    actionDiv.className = 'task-actions';

    const editBtn = document.createElement('button');
    editBtn.className = 'btn btn-secondary btn-sm';
    editBtn.textContent = 'Edit';
    editBtn.addEventListener('click', () => handleEditTask(task));

    const deleteBtn = document.createElement('button');
    deleteBtn.className = 'btn btn-secondary btn-sm';
    deleteBtn.style.color = 'var(--danger)';
    deleteBtn.textContent = 'Delete';
    deleteBtn.addEventListener('click', () => handleDeleteTask(task.id));

    actionDiv.appendChild(editBtn);
    actionDiv.appendChild(deleteBtn);

    item.appendChild(contentDiv);
    item.appendChild(actionDiv);

    taskListContainer.appendChild(item);
  });
}

// Client Side Validation & Add Task
async function handleAddTask(e) {
  e.preventDefault();
  const titleInput = document.getElementById('taskTitle');
  const titleVal = titleInput.value.trim();

  // Validation
  if (!titleVal) {
    titleError.textContent = 'Task title is required and cannot be blank.';
    titleError.classList.remove('hidden');
    return;
  } else {
    titleError.classList.add('hidden');
  }

  const priority = document.getElementById('taskPriority').value.toLowerCase();

  if (!currentProjectId) {
    alert('Please select a project first');
    return;
  }
  const dueDate = document.getElementById('taskDueDate').value.trim() || null;

  try {
    const res = await fetch(`${API_BASE}/tasks`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: titleVal,
        priority: priority.toLowerCase(),
        due_date: dueDate,
        status: 'todo',
        project_id: currentProjectId
      })
    });

    if (res.ok) {
      addTaskForm.reset();
      loadTasksForProject(currentProjectId);
    }
  } catch (err) {
    console.error('Error creating task:', err);
  }
}

// AI Quick Add
async function handleQuickAddTask(e) {
  e.preventDefault();
  const desc = document.getElementById('quickDesc').value.trim();
  if (!desc) return;

  try {
    const res = await fetch(`${API_BASE}/tasks/quick-add`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ description: desc, project_id: currentProjectId })
    });

    if (res.ok) {
      quickAddForm.reset();
      loadTasksForProject(currentProjectId);
    }
  } catch (err) {
    console.error('Error quick adding task:', err);
  }
}

async function handleEditTask(task) {
  const newTitle = prompt('Update task title:', task.title);
  if (!newTitle || !newTitle.trim()) return;

  try {
    const res = await fetch(`${API_BASE}/tasks/${task.id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: newTitle.trim() })
    });
    if (res.ok) loadTasksForProject(currentProjectId);
  } catch (err) {
    console.error('Error updating task:', err);
  }
}

async function handleDeleteTask(taskId) {
  if (!confirm('Are you sure you want to delete this task?')) return;

  try {
    const res = await fetch(`${API_BASE}/tasks/${taskId}`, { method: 'DELETE' });
    if (res.ok) loadTasksForProject(currentProjectId);
  } catch (err) {
    console.error('Error deleting task:', err);
  }
}

// Sorting & Searching Endpoints Integration
async function handleSortPriority() {
  try {
    const res = await fetch(`${API_BASE}/tasks?project_id=${currentProjectId}&sort=priority`);
    if (res.ok) {
      const sortedTasks = await res.json();
      renderTaskList(sortedTasks);
    }
  } catch (err) {
    console.error('Error sorting tasks:', err);
  }
}

async function handleSearchTask() {
  const query = searchInput.value.trim();
  if (!query) return;

  try {
    const res = await fetch(`${API_BASE}/tasks/search?title=${encodeURIComponent(query)}&algo=binary`);
    if (res.status === 404) {
      alert('Task not found');
      return;
    }
    const task = await res.json();
    renderTaskList([task]);
  } catch (err) {
    console.error('Error searching task:', err);
  }
}