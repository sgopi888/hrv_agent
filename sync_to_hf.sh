#!/bin/bash

# Configuration
SOURCE_DIR=$(pwd)
DEST_DIR="../hrv-agent-mcp"  # Assumes hrv-agent-mcp is a sibling directory

echo "========================================="
echo " 🔄 Syncing HRV Agent to Hugging Face"
echo "========================================="
echo "Source: $SOURCE_DIR"
echo "Dest:   $DEST_DIR"
echo

# 1. Check if destination exists
if [ ! -d "$DEST_DIR" ]; then
  echo "❌ ERROR: Destination directory '$DEST_DIR' not found."
  echo "Please clone the repo first: git clone https://huggingface.co/spaces/sgopi/hrv-agent-mcp $DEST_DIR"
  exit 1
fi

# 2. Copy Files
echo "📂 Copying files..."

# Copy core agent code
rm -rf "$DEST_DIR/hrv_agent"
cp -r hrv_agent "$DEST_DIR/"

# Copy server code
cp mcp_server.py "$DEST_DIR/"

# Copy Dockerfile (use the one we created for HF)
if [ -f "hf_deployment/Dockerfile" ]; then
    cp hf_deployment/Dockerfile "$DEST_DIR/"
else
    echo "⚠️ Warning: Using local Dockerfile (ensure it is HF compatible)"
    cp Dockerfile "$DEST_DIR/"
fi

# Merge requirements
echo "📝 Merging requirements..."
cat requirements.txt requirements-mcp.txt > "$DEST_DIR/requirements.txt"

# Copy README if it exists in deployment folder, otherwise keep existing
if [ -f "hf_deployment/README.md" ]; then
    cp hf_deployment/README.md "$DEST_DIR/"
fi

echo "✅ Files copied."
echo

# 3. Deploy (Git Push)
cd "$DEST_DIR" || exit

# Verify remote is Hugging Face
REMOTE_URL=$(git remote get-url origin)
if [[ "$REMOTE_URL" != *"huggingface.co"* ]]; then
  echo "❌ ERROR: Remote 'origin' in $DEST_DIR does NOT point to Hugging Face."
  echo "Current remote: $REMOTE_URL"
  exit 1
fi

echo "✅ Remote verified: $REMOTE_URL"

# Git operations
echo "📦 Staging changes..."
git add .

# Check if there are changes
if git diff-index --quiet HEAD --; then
    echo "no changes to commit"
else
    COMMIT_MSG="Auto-deploy: $(date '+%Y-%m-%d %H:%M:%S')"
    git commit -m "$COMMIT_MSG"
    echo "✅ Commit created: $COMMIT_MSG"
    
    echo "⬆️ Pushing to Hugging Face..."
    git push origin main
    echo "✅ Pushed successfully."
fi

echo
echo "========================================="
echo " 🎉 Sync & Deployment complete!"
echo " 💻 Visit your space: https://huggingface.co/spaces/sgopi/hrv-agent-mcp"
echo "========================================="
