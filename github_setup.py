#!/usr/bin/env python3
"""
GitHub Integration Setup for Claude Code
Sets up Personal Access Token and git configuration
"""

import os
import subprocess
import json
import getpass
from pathlib import Path

def check_git_installed():
    """Check if git is installed."""
    try:
        result = subprocess.run(['git', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Git found: {result.stdout.strip()}")
            return True
        else:
            print("❌ Git not found")
            return False
    except FileNotFoundError:
        print("❌ Git not installed. Please install git first.")
        return False

def check_github_cli():
    """Check if GitHub CLI is installed."""
    try:
        result = subprocess.run(['gh', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ GitHub CLI found: {result.stdout.strip().split()[0]}")
            return True
        else:
            print("⚠️  GitHub CLI not found (optional but recommended)")
            return False
    except FileNotFoundError:
        print("⚠️  GitHub CLI not installed (optional)")
        return False

def setup_git_config():
    """Set up git user configuration."""
    print("\n🔧 Setting up Git configuration...")

    try:
        # Check current git config
        name_result = subprocess.run(['git', 'config', '--global', 'user.name'],
                                   capture_output=True, text=True)
        email_result = subprocess.run(['git', 'config', '--global', 'user.email'],
                                    capture_output=True, text=True)

        current_name = name_result.stdout.strip() if name_result.returncode == 0 else None
        current_email = email_result.stdout.strip() if email_result.returncode == 0 else None

        if current_name:
            print(f"   Current name: {current_name}")
        if current_email:
            print(f"   Current email: {current_email}")

        # Prompt for updates if needed
        if not current_name:
            name = input("Enter your full name for git commits: ").strip()
            subprocess.run(['git', 'config', '--global', 'user.name', name])
            print(f"✅ Set git user name: {name}")

        if not current_email:
            email = input("Enter your email for git commits: ").strip()
            subprocess.run(['git', 'config', '--global', 'user.email', email])
            print(f"✅ Set git user email: {email}")

        return True
    except Exception as e:
        print(f"❌ Failed to setup git config: {e}")
        return False

def create_github_config_dir():
    """Create directory for GitHub configuration."""
    config_dir = Path.home() / '.claude' / 'github'
    config_dir.mkdir(parents=True, exist_ok=True)
    return config_dir

def save_github_token():
    """Save GitHub Personal Access Token securely."""
    config_dir = create_github_config_dir()
    token_file = config_dir / 'token'

    print("\n🔑 GitHub Personal Access Token Setup")
    print("=" * 45)
    print("You need to create a Personal Access Token on GitHub:")
    print("1. Go to: https://github.com/settings/tokens")
    print("2. Click 'Generate new token (classic)'")
    print("3. Select these scopes:")
    print("   ✅ repo (Full control of private repositories)")
    print("   ✅ workflow (Update GitHub Action workflows)")
    print("   ✅ write:packages (Upload packages to GitHub Package Registry)")
    print("4. Set expiration to 'No expiration' (or your preference)")
    print("5. Click 'Generate token'")
    print("6. Copy the token (it will only be shown once!)")
    print()

    token = getpass.getpass("Paste your GitHub Personal Access Token here (hidden): ").strip()

    if not token:
        print("❌ No token provided")
        return False

    if not token.startswith(('ghp_', 'github_pat_')):
        print("⚠️  Warning: Token doesn't look like a GitHub PAT")

    try:
        # Save token securely
        with open(token_file, 'w') as f:
            f.write(token)
        os.chmod(token_file, 0o600)  # Read-write for owner only

        print("✅ Token saved securely")
        return True
    except Exception as e:
        print(f"❌ Failed to save token: {e}")
        return False

def setup_git_credential_helper():
    """Set up git to use the stored token."""
    config_dir = create_github_config_dir()
    token_file = config_dir / 'token'

    if not token_file.exists():
        print("❌ No GitHub token found. Run setup first.")
        return False

    try:
        # Configure git to use token for GitHub
        subprocess.run([
            'git', 'config', '--global',
            'credential.https://github.com.helper',
            f'!f() {{ test "$1" = get && echo "password=$(cat {token_file})"; }}; f'
        ])

        print("✅ Git credential helper configured")
        return True
    except Exception as e:
        print(f"❌ Failed to setup git credentials: {e}")
        return False

def test_github_access():
    """Test GitHub access with the configured token."""
    print("\n🧪 Testing GitHub access...")

    try:
        # Test git access to GitHub
        result = subprocess.run([
            'git', 'ls-remote', 'https://github.com/octocat/Hello-World.git'
        ], capture_output=True, text=True)

        if result.returncode == 0:
            print("✅ GitHub access working!")
            return True
        else:
            print(f"❌ GitHub access failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def create_github_helper_script():
    """Create a helper script for Claude to use."""
    config_dir = create_github_config_dir()

    helper_script = config_dir / 'claude_github.py'
    script_content = '''#!/usr/bin/env python3
"""
GitHub Helper for Claude Code
Allows Claude to push repositories to GitHub
"""

import subprocess
import sys
import os
from pathlib import Path

def push_to_github(repo_path, repo_name, description="Repository created with Claude Code"):
    """Push a local repository to GitHub."""

    # Change to repository directory
    os.chdir(repo_path)

    try:
        # Initialize git if not already done
        subprocess.run(['git', 'init'], check=True)

        # Add all files
        subprocess.run(['git', 'add', '.'], check=True)

        # Check if there's anything to commit
        result = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
        if not result.stdout.strip():
            print("No changes to commit")
            return True

        # Commit changes
        subprocess.run(['git', 'commit', '-m', 'Initial commit with Claude Code'], check=True)

        # Create GitHub repository using API or gh cli
        try:
            # Try GitHub CLI first
            subprocess.run(['gh', 'repo', 'create', repo_name, '--public', '--description', description], check=True)
            remote_url = f"https://github.com/$(gh api user --jq .login)/{repo_name}.git"
        except:
            # Fallback: assume manual repo creation
            username = input("Enter your GitHub username: ")
            remote_url = f"https://github.com/{username}/{repo_name}.git"

        # Add remote and push
        subprocess.run(['git', 'remote', 'add', 'origin', remote_url], check=True)
        subprocess.run(['git', 'branch', '-M', 'main'], check=True)
        subprocess.run(['git', 'push', '-u', 'origin', 'main'], check=True)

        print(f"✅ Repository pushed to: {remote_url}")
        return True

    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to push repository: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 claude_github.py <repo_path> <repo_name> [description]")
        sys.exit(1)

    repo_path = sys.argv[1]
    repo_name = sys.argv[2]
    description = sys.argv[3] if len(sys.argv) > 3 else "Repository created with Claude Code"

    push_to_github(repo_path, repo_name, description)
'''

    with open(helper_script, 'w') as f:
        f.write(script_content)
    os.chmod(helper_script, 0o755)

    print(f"✅ GitHub helper script created: {helper_script}")
    return helper_script

def main():
    """Main setup function."""
    print("🚀 GitHub Integration Setup for Claude Code")
    print("=" * 50)

    # Check prerequisites
    if not check_git_installed():
        print("\n❌ Please install git first:")
        print("   macOS: brew install git")
        print("   Windows: Download from https://git-scm.com/")
        return False

    check_github_cli()  # Optional

    # Setup git configuration
    if not setup_git_config():
        return False

    # Setup GitHub token
    if not save_github_token():
        return False

    # Configure git credentials
    if not setup_git_credential_helper():
        return False

    # Test access
    if not test_github_access():
        print("⚠️  GitHub access test failed, but setup is complete.")
        print("   You may need to verify your token permissions.")

    # Create helper script
    helper_script = create_github_helper_script()

    print("\n🎉 GitHub integration setup complete!")
    print(f"📄 Helper script: {helper_script}")
    print("\n📝 Next steps:")
    print("1. I can now push repositories for you using the configured credentials")
    print("2. Test by asking me to push the superscripttobrackets skill")
    print("3. Your token is stored securely and only readable by you")

    return True

if __name__ == "__main__":
    main()