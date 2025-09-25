// 简易本地缓存认证（仅前端演示用）

const LS_USERS = 'ccw_users'; // 记录用户数组 [{username, passwordHash}]
const LS_TOKEN = 'ccw_token'; // 当前登录token
const LS_PROFILE = 'ccw_profile'; // 当前登录资料 {username}

function sha(s: string): string {
  // 简易hash（非安全，仅演示）
  let h = 0;
  for (let i = 0; i < s.length; i++) {
    h = (h << 5) - h + s.charCodeAt(i);
    h |= 0;
  }
  return String(h);
}

export function isAuthed(): boolean {
  return !!localStorage.getItem(LS_TOKEN);
}

export function currentUser(): { username: string } | null {
  const s = localStorage.getItem(LS_PROFILE);
  return s ? JSON.parse(s) : null;
}

function loadUsers(): Array<{ username: string; passwordHash: string }>{
  try {
    const s = localStorage.getItem(LS_USERS);
    return s ? JSON.parse(s) : [];
  } catch {
    return [];
  }
}

function saveUsers(arr: Array<{ username: string; passwordHash: string }>): void {
  localStorage.setItem(LS_USERS, JSON.stringify(arr));
}

export function register(username: string, password: string): void {
  username = username.trim();
  if (!username || !password) throw new Error('请输入用户名和密码');
  const users = loadUsers();
  if (users.some(u => u.username === username)) throw new Error('用户名已存在');
  users.push({ username, passwordHash: sha(password) });
  saveUsers(users);
}

export function login(username: string, password: string): void {
  const users = loadUsers();
  const u = users.find(u => u.username === username.trim());
  if (!u) throw new Error('用户不存在');
  if (u.passwordHash !== sha(password)) throw new Error('密码错误');
  const token = `${username}-${Date.now()}`;
  localStorage.setItem(LS_TOKEN, token);
  localStorage.setItem(LS_PROFILE, JSON.stringify({ username }));
}

export function logout(): void {
  localStorage.removeItem(LS_TOKEN);
  localStorage.removeItem(LS_PROFILE);
}


