#!/usr/bin/env python3
"""
Claude GitHub Push Helper
Allows Claude Code to push repositories to GitHub using stored credentials
"""

import os
import subprocess
import sys
from pathlib import Path

def check_github_token():
    """Check if GitHub token is available."""
    token_file = Path.home() / '.claude' / 'github' / 'token'
    if token_file.exists():
        print("✅ GitHub token found")
        return True
    else:
        print("❌ GitHub token not found. Please run setup first.")
        return False

def push_repository(repo_path, repo_name, description="Repository created with Claude Code", private=False):
    """Push a local directory to a new GitHub repository."""

    print(f"🚀 Pushing {repo_name} to GitHub...")

    if not check_github_token():
        return False

    # Convert to absolute path
    repo_path = Path(repo_path).resolve()

    if not repo_path.exists():
        print(f"❌ Directory not found: {repo_path}")
        return False

    # Change to repository directory
    original_dir = Path.cwd()
    os.chdir(repo_path)

    try:
        # Initialize git if needed
        if not (repo_path / '.git').exists():
            subprocess.run(['git', 'init'], check=True, capture_output=True)
            print("✅ Git repository initialized")

        # Add all files
        subprocess.run(['git', 'add', '.'], check=True, capture_output=True)

        # Check if there are changes to commit
        result = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
        if result.stdout.strip():
            # Commit changes
            subprocess.run(['git', 'commit', '-m', 'Initial commit with Claude Code'],
                         check=True, capture_output=True)
            print("✅ Changes committed")
        else:
            print("ℹ️ No new changes to commit")

        # Try to create GitHub repository using GitHub CLI
        try:
            privacy_flag = '--private' if private else '--public'
            subprocess.run(['gh', 'repo', 'create', repo_name, privacy_flag,
                          '--description', description, '--confirm'],
                         check=True, capture_output=True)
            print(f"✅ GitHub repository '{repo_name}' created")

            # Get the remote URL
            result = subprocess.run(['gh', 'repo', 'view', '--json', 'url'],
                                  capture_output=True, text=True, check=True)
            import json
            repo_url = json.loads(result.stdout)['url']

        except subprocess.CalledProcessError as e:
            print(f"⚠️  GitHub CLI failed, trying fallback method...")

            # Fallback: Get username and construct URL
            try:
                result = subprocess.run(['gh', 'api', 'user', '--jq', '.login'],
                                      capture_output=True, text=True, check=True)
                username = result.stdout.strip()
                repo_url = f"https://github.com/{username}/{repo_name}"
            except:
                print("❌ Could not determine GitHub username")
                return False

        # Add remote origin if not exists
        try:
            subprocess.run(['git', 'remote', 'get-url', 'origin'],
                         check=True, capture_output=True)
            print("ℹ️ Remote origin already exists")
        except subprocess.CalledProcessError:
            remote_url = repo_url.replace('https://github.com/', 'https://github.com/') + '.git'
            subprocess.run(['git', 'remote', 'add', 'origin', remote_url],
                         check=True, capture_output=True)
            print("✅ Remote origin added")

        # Set main branch and push
        subprocess.run(['git', 'branch', '-M', 'main'], check=True, capture_output=True)
        subprocess.run(['git', 'push', '-u', 'origin', 'main'], check=True, capture_output=True)

        print(f"🎉 Repository successfully pushed to: {repo_url}")
        return True

    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to push repository: {e}")
        # Print more details for debugging
        if e.stderr:
            print(f"Error details: {e.stderr.decode() if isinstance(e.stderr, bytes) else e.stderr}")
        return False

    finally:
        # Return to original directory
        os.chdir(original_dir)

def main():
    """Main function for command line usage."""
    if len(sys.argv) < 3:
        print("Usage: python3 claude_github_push.py <repo_path> <repo_name> [description] [--private]")
        print("Example: python3 claude_github_push.py ~/.claude/skills/myskill myskill 'My awesome skill'")
        sys.exit(1)

    repo_path = sys.argv[1]
    repo_name = sys.argv[2]
    description = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else "Repository created with Claude Code"
    private = '--private' in sys.argv

    success = push_repository(repo_path, repo_name, description, private)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()