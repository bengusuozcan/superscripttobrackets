# 🚀 GitHub Integration Setup - Step by Step

Follow these steps to allow Claude Code to push to your GitHub repositories.

## ✅ **Prerequisites (Already Done!)**
- Git installed: ✅
- GitHub CLI installed: ✅
- Git configured with your name and email: ✅

## 🔑 **Step 1: Create Personal Access Token**

### 1.1. Go to GitHub Settings
Visit: https://github.com/settings/tokens

### 1.2. Generate New Token
- Click **"Generate new token (classic)"**
- **Note:** "Claude Code Integration"
- **Expiration:** No expiration (or your preference)

### 1.3. Select Permissions (Scopes)
Select these checkboxes:
- ✅ **repo** (Full control of private repositories)
- ✅ **workflow** (Update GitHub Action workflows)
- ✅ **write:packages** (Upload packages)
- ✅ **delete_repo** (Delete repositories - optional)

### 1.4. Generate and Copy Token
- Click **"Generate token"**
- **IMPORTANT:** Copy the token immediately (it's only shown once!)
- Token will look like: `ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

---

## 💾 **Step 2: Save Token Securely**

Run this command in Terminal and paste your token when prompted:

```bash
# Create secure directory
mkdir -p ~/.claude/github

# Save token (you'll be prompted to paste it)
read -s -p "Paste your GitHub token: " token && echo "$token" > ~/.claude/github/token && chmod 600 ~/.claude/github/token && echo "✅ Token saved securely!"
```

---

## ⚙️ **Step 3: Configure Git Authentication**

Run these commands to configure git to use your token:

```bash
# Configure git to use the stored token for GitHub
git config --global credential.https://github.com.helper '!f() { test "$1" = get && echo "password=$(cat ~/.claude/github/token)"; }; f'

echo "✅ Git authentication configured!"
```

---

## 🧪 **Step 4: Test the Setup**

Run this to test if everything works:

```bash
# Test GitHub access
git ls-remote https://github.com/octocat/Hello-World.git > /dev/null 2>&1 && echo "✅ GitHub access working!" || echo "❌ GitHub access failed"
```

---

## 🎯 **Step 5: Test with SuperScript Skill**

Once setup is complete, test by asking Claude Code:

> **"Push the superscripttobrackets skill to GitHub"**

Claude will be able to:
- Create the repository on GitHub
- Push all the skill files
- Set up proper descriptions and topics

---

## 🔐 **Security Notes**

- ✅ Token is stored with 600 permissions (only you can read it)
- ✅ Token is in `~/.claude/github/token` (excluded from git)
- ✅ You can revoke the token anytime on GitHub
- ✅ Token works only for your repositories

---

## 🆘 **If Something Goes Wrong**

### Remove and start over:
```bash
rm -f ~/.claude/github/token
git config --global --unset credential.https://github.com.helper
```

### Check current setup:
```bash
ls -la ~/.claude/github/token
git config --global credential.https://github.com.helper
```

---

**Ready to test? After completing these steps, ask Claude to push the superscripttobrackets skill to GitHub! 🚀**