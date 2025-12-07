# LLM Launcher Integration Guide

## 🚀 **Overview**

The EPAM CV Processing Tool now includes a sophisticated LLM launcher system that automatically navigates to the correct folder and launches your chosen LLM (Cursor, Claude, Gemini, or Codex) with proper context for CV processing.

## 🎯 **How It Works**

### **1. Automatic Workspace Preparation**
- CLI automatically copies job description and CV files to `workspace/input/`
- Ensures all workspace directories exist
- Prepares the environment for LLM processing

### **2. Context File Generation**
- Creates detailed context files for each LLM provider
- Includes complete workflow instructions
- Provides file locations and required commands
- Contains quality standards and validation requirements

### **3. LLM Launching**
- **Cursor**: Runs `cursor <workspace>` command
- **Claude**: Runs `claude <workspace>` command
- **Gemini**: Runs `gemini <workspace>` command  
- **Codex**: Runs `codex <workspace>` command

### **4. Progress Monitoring**
- Tracks LLM processing status
- Monitors output generation
- Provides completion notifications

## 📋 **Usage Examples**

### **Basic LLM Processing**
```bash
# Process with Cursor (default)
python main.py process --llm-provider cursor

# Process with Claude
python main.py process --llm-provider claude

# Process with Gemini
python main.py process --llm-provider gemini

# Process with Codex
python main.py process --llm-provider codex
```

### **Advanced Options**
```bash
# Launch LLM and return immediately (don't wait)
python main.py process --llm-provider cursor --no-wait

# Check processing status
python main.py llm-status

# Process with cleanup
python main.py process --llm-provider claude --cleanup
```

## 🔧 **Configuration**

### **LLM Provider Settings**
```yaml
llm:
  default_provider: "cursor"
  providers:
    cursor:
      command: "cursor"
      args: ["{workspace}"]
      context_file: "cursor_context.md"
    claude:
      url: "https://claude.ai"
      context_file: "claude_context.md"
    gemini:
      url: "https://gemini.google.com"
      context_file: "gemini_context.md"
    codex:
      url: "https://platform.openai.com/playground"
      context_file: "codex_context.md"
  timeout_seconds: 3600
  check_interval: 10
```

### **Customizing LLM Providers**
You can customize the LLM provider settings in `config.yaml`:

```yaml
llm:
  default_provider: "claude"  # Change default provider
  providers:
    cursor:
      command: "/path/to/cursor"  # Custom Cursor path
      args: ["{workspace}", "--new-window"]
    claude:
      url: "https://claude.ai"
      context_file: "my_claude_context.md"  # Custom context file
```

## 📁 **Context Files**

The CLI creates detailed context files for each LLM provider:

### **Cursor Context (`cursor_context.md`)**
- Opens Cursor with the workspace folder
- Provides direct access to all configuration files
- Includes step-by-step workflow instructions

### **Claude Context (`claude_context.md`)**
- Complete workflow instructions for Claude
- File locations and structure
- Required commands and validation steps

### **Gemini Context (`gemini_context.md`)**
- Tailored instructions for Gemini
- Same comprehensive workflow guidance
- Browser-based processing instructions

### **Codex Context (`codex_context.md`)**
- Instructions optimized for Codex
- OpenAI playground integration
- Complete processing workflow

## 🔄 **Workflow Integration**

### **Traditional Processing vs LLM Processing**

#### **Traditional Processing**
```bash
python main.py process
# Uses built-in batch processor with placeholder AI logic
```

#### **LLM Processing**
```bash
python main.py process --llm-provider cursor
# Launches Cursor with complete AI agent workflow
```

### **Hybrid Approach**
You can use both approaches:
1. **LLM Processing**: For complex CV transformations using AI agents
2. **Traditional Processing**: For simple file conversions and basic operations

## 🎛️ **LLM Provider Details**

### **Cursor Integration**
- **Best for**: Developers who prefer IDE-based AI assistance
- **Features**: Direct workspace access, file navigation, integrated AI
- **CLI Command**: `cursor <workspace>`
- **Context**: Full project context with all configuration files

### **Claude Integration**
- **Best for**: Detailed AI conversations and complex reasoning
- **Features**: CLI-based interface, comprehensive context
- **CLI Command**: `claude <workspace>`
- **Context**: Detailed workflow instructions and file structure

### **Gemini Integration**
- **Best for**: Google ecosystem users and multimodal processing
- **Features**: CLI-based interface, Google integration
- **CLI Command**: `gemini <workspace>`
- **Context**: Complete workflow with Google-optimized instructions

### **Codex Integration**
- **Best for**: OpenAI ecosystem users and code-focused processing
- **Features**: CLI-based interface, OpenAI integration
- **CLI Command**: `codex <workspace>`
- **Context**: Technical workflow with OpenAI-specific guidance

## 📊 **Status Monitoring**

### **Check Processing Status**
```bash
python main.py llm-status
```

**Output Example:**
```
🤖 LLM Processing Status
==============================
Provider: cursor
Workspace: /path/to/epam-cv-main
Outputs: 3 files
Reports: 2 files

📄 Output Files:
  - John Smith - Senior Developer.md
  - Jane Doe - Lead Engineer.md
  - Bob Johnson - Principal Architect.md

📊 Reports:
  - EPAM - John Smith - Summary Report.md
  - EPAM - Senior Developer Position - Summary Report.md
```

## 🚨 **Troubleshooting**

### **Common Issues**

#### **LLM CLI Not Launching**
```bash
# Check if LLM CLI is installed and in PATH
which cursor
which claude
which gemini
which codex

# Install LLM CLI if missing
# Cursor: https://cursor.sh
# Claude: npm install -g @anthropic-ai/cli
# Gemini: npm install -g @google/gemini-cli
# Codex: npm install -g openai

# Check configuration
python main.py validate
```

#### **Context Files Not Created**
```bash
# Ensure workspace directories exist
python main.py process --llm-provider cursor --cleanup
```

#### **Processing Not Completing**
```bash
# Check status
python main.py llm-status

# Increase timeout in config.yaml
llm:
  timeout_seconds: 7200  # 2 hours
```

### **CLI Command Not Found**
If the LLM CLI command is not found:
1. Verify the CLI is installed
2. Check that it's in your system PATH
3. Try alternative commands (see `config.yaml` for fallback commands)
4. Manually run: `<llm-command> /path/to/workspace`

## 🔮 **Future Enhancements**

### **Planned Features**
- **API Integration**: Direct API calls to LLM providers
- **Real-time Monitoring**: Live progress updates
- **Custom Prompts**: User-defined context templates
- **Batch LLM Processing**: Multiple LLM providers simultaneously
- **Result Comparison**: Compare outputs from different LLMs

### **Advanced Configuration**
- **Custom Context Templates**: User-defined context files
- **Provider-specific Settings**: Fine-tuned configurations
- **Integration Hooks**: Custom pre/post processing scripts
- **Multi-provider Workflows**: Chain different LLMs for different tasks

## ✅ **Benefits**

### **For Users**
- **Seamless Integration**: No need to manually navigate folders
- **Consistent Context**: Same instructions across all LLM providers
- **Progress Tracking**: Know when processing is complete
- **Flexibility**: Choose your preferred LLM provider

### **For Developers**
- **Modular Architecture**: Easy to add new LLM providers
- **Configuration-driven**: Customizable without code changes
- **Error Handling**: Robust error handling and recovery
- **Logging**: Comprehensive logging for debugging

### **For Operations**
- **Automation**: Fully automated LLM launching
- **Monitoring**: Built-in status monitoring
- **Scalability**: Easy to scale across different environments
- **Maintenance**: Self-contained with minimal dependencies

## 🎉 **Conclusion**

The LLM launcher system transforms the EPAM CV Processing Tool from a manual, AI-agent-dependent process into a fully automated system that:

1. **Automatically prepares** your workspace
2. **Launches your chosen LLM** with proper context
3. **Monitors progress** and completion
4. **Integrates results** back into the CLI workflow

This provides the best of both worlds: the power and intelligence of AI agents with the automation and reliability of a CLI tool.
