#!/bin/bash

# Script to push the Stock News Sentiment Analysis project to GitHub
# Usage: ./push_to_github.sh <your-github-repo-url>

if [ -z "$1" ]; then
    echo "❌ Error: GitHub repository URL is required"
    echo ""
    echo "Usage: ./push_to_github.sh <your-github-repo-url>"
    echo ""
    echo "Example:"
    echo "  ./push_to_github.sh https://github.com/username/stock-news-sentiment.git"
    echo "  ./push_to_github.sh git@github.com:username/stock-news-sentiment.git"
    echo ""
    echo "If you haven't created a GitHub repository yet:"
    echo "  1. Go to https://github.com/new"
    echo "  2. Create a new repository (e.g., 'stock-news-sentiment')"
    echo "  3. Copy the repository URL"
    echo "  4. Run this script with the URL"
    exit 1
fi

REPO_URL=$1

echo "🚀 Pushing Stock News Sentiment Analysis to GitHub..."
echo ""

# Check if remote already exists
if git remote get-url origin > /dev/null 2>&1; then
    echo "⚠️  Remote 'origin' already exists. Updating..."
    git remote set-url origin "$REPO_URL"
else
    echo "➕ Adding remote 'origin'..."
    git remote add origin "$REPO_URL"
fi

echo ""
echo "📤 Pushing to GitHub..."
echo ""

# Push to GitHub
git branch -M main
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Successfully pushed to GitHub!"
    echo ""
    echo "🌐 Your repository is now available at:"
    echo "   $REPO_URL"
    echo ""
    echo "📝 Next steps:"
    echo "   1. Visit your repository on GitHub"
    echo "   2. Add a description and topics"
    echo "   3. Consider adding a LICENSE file"
    echo "   4. Share your project!"
else
    echo ""
    echo "❌ Failed to push to GitHub"
    echo ""
    echo "Common issues:"
    echo "  - Repository doesn't exist (create it on GitHub first)"
    echo "  - Authentication required (use GitHub CLI or SSH keys)"
    echo "  - Wrong repository URL"
    echo ""
    echo "To authenticate:"
    echo "  - Install GitHub CLI: brew install gh (macOS) or visit https://cli.github.com"
    echo "  - Run: gh auth login"
    echo "  - Or set up SSH keys: https://docs.github.com/en/authentication/connecting-to-github-with-ssh"
    exit 1
fi

