# LLM CLI Commands Update

## **Summary of Changes**

Updated the LLM launcher to execute CLI commands directly instead of opening browsers.

## **New Behavior**

### **Before (Browser-based)**
- Claude: Opened `https://claude.ai` in browser
- Gemini: Opened `https://gemini.google.com` in browser
- Codex: Opened `https://platform.openai.com/playground` in browser

### **After (CLI-based)**
- Claude: Runs `claude <workspace>` command
- Gemini: Runs `gemini <workspace>` command  
- Codex: Runs `codex <workspace>` command
- Cursor: Runs `cursor <workspace>` command (unchanged)

## **How It Works**

When you run:
```bash
python main.py process --llm-provider claude
```

The CLI will:
1. Prepare workspace with files
2. Create `claude_context.md` with instructions
3. Execute: `claude /path/to/workspace`
4. Monitor for completion

## **Installation Requirements**

Users need to have the respective CLI tools installed:

### **Cursor**
```bash
# Install from https://cursor.sh
which cursor  # Verify installation
```

### **Claude**
```bash
# Install Anthropic CLI
npm install -g @anthropic-ai/cli
which claude  # Verify installation
```

### **Gemini**
```bash
# Install Google Gemini CLI
npm install -g @google/gemini-cli
which gemini  # Verify installation
```

### **Codex/OpenAI**
```bash
# Install OpenAI CLI
npm install -g openai
which codex  # or: which openai
```

## **Fallback Commands**

The launcher tries multiple command variations for each provider:

### **Claude**
- `claude <workspace>`
- `claude-cli <workspace>`
- `npx claude <workspace>`

### **Gemini**
- `gemini <workspace>`
- `gemini-cli <workspace>`
- `google-gemini <workspace>`
- `npx gemini <workspace>`

### **Codex**
- `codex <workspace>`
- `openai <workspace>`
- `openai-cli <workspace>`
- `npx codex <workspace>`

## **Configuration**

Updated `config.yaml` to reflect CLI commands:

```yaml
llm:
  default_provider: "cursor"
  providers:
    cursor:
      command: "cursor"
      args: ["{workspace}"]
      fallback_commands: ["code"]
    claude:
      command: "claude"
      args: ["{workspace}"]
      fallback_commands: ["claude-cli", "npx claude"]
    gemini:
      command: "gemini"
      args: ["{workspace}"]
      fallback_commands: ["gemini-cli", "google-gemini", "npx gemini"]
    codex:
      command: "codex"
      args: ["{workspace}"]
      fallback_commands: ["openai", "openai-cli", "npx codex"]
```

## **Error Handling**

If a CLI command is not found, the system will:
1. Try fallback commands
2. Return error with helpful suggestion
3. Provide the command to run manually

Example error:
```
Could not launch Claude CLI. Please ensure it is installed and in PATH.
Suggestion: Run: claude /path/to/workspace
```

## **Benefits**

### **✅ Advantages**
- **Native Integration**: Direct CLI integration, no browser required
- **Automation**: Fully automated workflow
- **Consistency**: Same interface across all providers
- **Flexibility**: Fallback commands for different installations

### **⚠️ Requirements**
- Users must install respective CLI tools
- CLIs must be in system PATH
- Some CLIs may require API keys/authentication

## **Usage Examples**

```bash
# Process with Claude CLI
python main.py process --llm-provider claude

# Process with Gemini CLI
python main.py process --llm-provider gemini

# Check status
python main.py llm-status

# Manual execution (if CLI fails)
claude /path/to/workspace
```

## **Files Updated**

1. **`cli/llm_launcher.py`**: Updated all `_launch_*` methods to use CLI commands
2. **`config.yaml`**: Changed provider configs from URLs to CLI commands
3. **`cli/config_manager.py`**: Updated default configurations
4. **`cli/config_validator.py`**: Updated sample configurations
5. **`README.md`**: Updated all documentation to reflect CLI commands
6. **`LLM_LAUNCHER_GUIDE.md`**: Updated integration guides

## **Testing**

To test the implementation:

```bash
# Verify CLI tools are installed
which cursor
which claude
which gemini
which codex

# Test with each provider
python main.py process --llm-provider cursor
python main.py process --llm-provider claude
python main.py process --llm-provider gemini
python main.py process --llm-provider codex

# Check processing status
python main.py llm-status
```

## **Troubleshooting**

### **Command Not Found**
```bash
# Install the CLI tool
npm install -g @anthropic-ai/cli  # for Claude
npm install -g @google/gemini-cli  # for Gemini
npm install -g openai              # for Codex

# Add to PATH if needed
export PATH=$PATH:/path/to/cli
```

### **Authentication Required**
Some CLIs may require API keys:
```bash
# Set environment variables
export ANTHROPIC_API_KEY="your-key"
export GOOGLE_API_KEY="your-key"
export OPENAI_API_KEY="your-key"
```

### **Manual Execution**
If automated launch fails, run manually:
```bash
cd /path/to/workspace
claude .  # or: gemini . or: codex .
```
