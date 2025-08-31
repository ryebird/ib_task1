function b64decode(b){ try { return atob(b); } catch(e){ return ""; } }

const encUser = document.querySelector('meta[name="enc-username-b64"]')?.content || "";
const encPass = document.querySelector('meta[name="enc-password-b64"]')?.content || "";
const USERNAME = b64decode(encUser);
const PASSWORD = b64decode(encPass);

const form = document.getElementById('loginForm');
const msg  = document.getElementById('msg');
const flag = document.getElementById('flag');

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  msg.textContent = "";
  flag.textContent = "";
  flag.hidden = true; 

  const fd = new FormData(form);
  const inputUser = fd.get('username') || "";
  const inputPass = fd.get('password') || "";

  if (inputUser !== USERNAME || inputPass !== PASSWORD) {
    msg.textContent = "wrong username or password";
    return;
  }

  const res  = await fetch('/login', { method: 'POST', body: fd });
  const data = await res.json();

  if (data.ok) {
    flag.textContent = data.flag;
    flag.hidden = false;
  } else {
    msg.textContent = data.msg || "wrong username or password";
    flag.hidden = true;
  }
});
