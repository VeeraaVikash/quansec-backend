#!/bin/bash
# QUANSEC Backend - Render Deployment Script
# Run this to prepare your repo for Render deployment

echo "🚀 QUANSEC Backend - Render Deployment Setup"
echo "=============================================="

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Check if Git is initialized
echo -e "${BLUE}Step 1: Checking Git...${NC}"
if [ ! -d .git ]; then
    echo -e "${YELLOW}Initializing Git repository...${NC}"
    git init
    git config user.name "Developer"
    git config user.email "dev@example.com"
else
    echo -e "${GREEN}✓ Git repository found${NC}"
fi

# Step 2: Create required files
echo -e "\n${BLUE}Step 2: Verifying required files...${NC}"

files_needed=("render.yaml" "requirements.txt" ".env.example" ".gitignore")

for file in "${files_needed[@]}"; do
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓ $file exists${NC}"
    else
        echo -e "${YELLOW}⚠ $file missing - create it manually${NC}"
    fi
done

# Step 3: Check requirements.txt has gunicorn
echo -e "\n${BLUE}Step 3: Verifying requirements.txt...${NC}"
if grep -q "gunicorn" requirements.txt; then
    echo -e "${GREEN}✓ gunicorn found in requirements.txt${NC}"
else
    echo -e "${YELLOW}⚠ gunicorn NOT found - add it:${NC}"
    echo "  gunicorn==21.2.0"
fi

# Step 4: Show Git status
echo -e "\n${BLUE}Step 4: Git Status${NC}"
git status

# Step 5: Instructions for user
echo -e "\n${GREEN}✓ Preparation Complete!${NC}"
echo -e "\n${BLUE}Next Steps:${NC}"
echo "1. Update .env.example with your secrets"
echo "2. Commit your changes:"
echo "   git add ."
echo "   git commit -m 'Prepare for Render deployment'"
echo "   git push origin main"
echo ""
echo "3. Go to render.com and create new Web Service"
echo "4. Connect your GitHub repository"
echo "5. Render will auto-detect render.yaml"
echo "6. Add environment variables in Render dashboard"
echo "7. Deploy!"
echo ""
echo -e "${YELLOW}Important:${NC}"
echo "- Never commit .env file (only .env.example)"
echo "- Set DATABASE_URL in Render environment variables"
echo "- Set JWT_SECRET_KEY in Render environment variables"
echo "- Add ALLOWED_ORIGINS with your frontend URL"
