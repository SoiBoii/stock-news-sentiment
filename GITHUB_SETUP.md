# GitHub Setup Guide

This guide will help you push your Stock News Sentiment Analysis project to GitHub.

## Prerequisites

- Git installed on your system
- A GitHub account
- GitHub repository created (or we'll create one)

## Step 1: Create a GitHub Repository

1. Go to [GitHub](https://github.com) and sign in
2. Click the **"+"** icon in the top right corner
3. Select **"New repository"**
4. Fill in the repository details:
   - **Repository name**: `stock-news-sentiment` (or your preferred name)
   - **Description**: "Full-stack application for automatic stock news sentiment analysis using AI"
   - **Visibility**: Choose Public or Private
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
5. Click **"Create repository"**

## Step 2: Push to GitHub

### Option A: Using the Provided Script (Easiest)

```bash
# From the project root directory
./push_to_github.sh https://github.com/YOUR_USERNAME/stock-news-sentiment.git
```

Replace `YOUR_USERNAME` with your GitHub username.

### Option B: Manual Push

```bash
# Add remote repository
git remote add origin https://github.com/YOUR_USERNAME/stock-news-sentiment.git

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

### Option C: Using SSH (If you have SSH keys set up)

```bash
# Add remote repository (SSH)
git remote add origin git@github.com:YOUR_USERNAME/stock-news-sentiment.git

# Push to GitHub
git push -u origin main
```

## Step 3: Authentication

If you're prompted for authentication:

### Option 1: GitHub CLI (Recommended)

```bash
# Install GitHub CLI
# macOS:
brew install gh

# Linux:
# Visit https://cli.github.com for installation instructions

# Authenticate
gh auth login

# Follow the prompts
```

### Option 2: Personal Access Token

1. Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token"
3. Select scopes: `repo` (full control of private repositories)
4. Copy the token
5. Use it as your password when pushing

### Option 3: SSH Keys

1. Generate SSH key (if you don't have one):
   ```bash
   ssh-keygen -t ed25519 -C "your_email@example.com"
   ```

2. Add SSH key to GitHub:
   - Copy public key: `cat ~/.ssh/id_ed25519.pub`
   - Go to GitHub Settings → SSH and GPG keys → New SSH key
   - Paste your public key

3. Use SSH URL for remote:
   ```bash
   git remote set-url origin git@github.com:YOUR_USERNAME/stock-news-sentiment.git
   ```

## Step 4: Verify Push

After pushing, visit your repository on GitHub:
```
https://github.com/YOUR_USERNAME/stock-news-sentiment
```

You should see:
- ✅ README.md
- ✅ CODE_EXPLAINER.md
- ✅ All project files
- ✅ Proper project structure

## Step 5: Enhance Your Repository

### Add Repository Description

On your GitHub repository page:
1. Click the gear icon (⚙️) next to "About"
2. Add description: "Full-stack AI-powered stock news sentiment analysis application"
3. Add topics: `python`, `fastapi`, `react`, `nlp`, `sentiment-analysis`, `finbert`, `stock-analysis`, `machine-learning`

### Add a License

If you want to add a license:

```bash
# Create LICENSE file (example: MIT License)
# Or download from: https://choosealicense.com/

# Add and commit
git add LICENSE
git commit -m "Add MIT License"
git push
```

### Update README Badges (Optional)

Add badges to your README.md:

```markdown
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.128.0-green.svg)
![React](https://img.shields.io/badge/React-19.2.4-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
```

## Troubleshooting

### Issue: "Repository not found"

**Solution**: 
- Verify the repository URL is correct
- Ensure the repository exists on GitHub
- Check if you have access to the repository

### Issue: "Authentication failed"

**Solution**:
- Use GitHub CLI: `gh auth login`
- Or use Personal Access Token
- Or set up SSH keys

### Issue: "Permission denied"

**Solution**:
- Check if you have write access to the repository
- Verify your GitHub credentials
- Try using SSH instead of HTTPS

### Issue: "Large files" warning

**Solution**:
- The `.gitignore` file should exclude large files
- If needed, use Git LFS for large files:
  ```bash
  git lfs install
  git lfs track "*.model"
  git add .gitattributes
  ```

## Next Steps

After successfully pushing to GitHub:

1. ✅ Share your repository with others
2. ✅ Add collaborators (if needed)
3. ✅ Set up GitHub Actions for CI/CD (optional)
4. ✅ Enable GitHub Pages for documentation (optional)
5. ✅ Create releases for versioning (optional)

## Useful Git Commands

```bash
# Check status
git status

# View commit history
git log --oneline

# View remote repositories
git remote -v

# Pull latest changes
git pull origin main

# Create a new branch
git checkout -b feature/new-feature

# Push a branch
git push -u origin feature/new-feature
```

## Support

If you encounter issues:
1. Check GitHub's documentation: https://docs.github.com
2. Review Git documentation: https://git-scm.com/doc
3. Check existing GitHub issues
4. Create a new issue with detailed error information

---

**Happy coding! 🚀**

