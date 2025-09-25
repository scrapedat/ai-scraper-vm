***CODE_COMPLETIONS*** FEEL FREE TO HELP IMPROVE ALL FILES USER:"example.py, example2.py" need to be combined into one file "combined.py" with no duplicate code. DO NOT DELETE ANY CODE UNTIL YOU HAVE REVIEWED, Refactor, IMPROVE, and ENHANCE.
any language you see below is supported. Here is the full list of languages:
ABNF	abnf
		banana phone
ABAP	abap
Windows Bat	bat
BibTeX	bibtex
Clojure	clojure
Coffeescript	coffeescript
C	c
C++	cpp
C#	csharp
Compose	dockercompose
CSS	css
CUDA C++	cuda-cpp
D	d
Dart	dart
Delphi	pascal
Diff	diff
Dockerfile	dockerfile
Erlang	erlang
F#	fsharp
Git	git-commit and git-rebase
Go	go
Groovy	groovy
Handlebars	handlebars
Haml	haml
Haskell	haskell
HTML	html
Ini	ini
Java	java
JavaScript	javascript
JavaScript JSX	javascriptreact
JSON	json
JSON with Comments	jsonc
Julia	julia
LaTeX	latex
Less	less
Lua	lua
Makefile	makefile
Markdown	markdown
Objective-C	objective-c
Objective-C++	objective-cpp
OCaml	ocaml
Pascal	pascal
Perl	perl and perl6
PHP	php
Plain Text	plaintext
PowerShell	powershell
Pug	jade, pug
Python	python
R	r
Razor (cshtml)	razor
Ruby	ruby
Rust	rust
SCSS	scss (syntax using curly brackets), sass (indented syntax)
ShaderLab	shaderlab
Shell Script (Bash)	shellscript
Slim	slim
SQL	sql
Stylus	stylus
Svelte	svelte
Swift	swift
TypeScript	typescript
TypeScript JSX	typescriptreact
TeX	tex
Visual Basic	vb
Vue	vue
Vue HTML	vue-html
XML	xml
XSL	xsl
YAML	yaml











- [x] Clarify Project Requirements
- [x] Scaffold the Project  
- [x] Customize the Project
- [x] Ensure Documentation is Complete

## Project Summary
AI-powered scraping VM with production-ready components:
- **Python Orchestration**: Complete system coordination (src/)
- **Chrome Integration**: Enhanced launcher script (scripts/chromebrowser.sh)
- **MQTT Communication**: Broker config and client (mqtt/, src/mqtt_client.py)
- **AI Scraping Logic**: Playwright automation (src/ai_scraper.py)
- **Extension Support**: Management and integration (extension/)
- **Docker Deployment**: Production-ready container (Dockerfile)
- **Comprehensive Documentation**: Usage, architecture, and examples

## Key Features Implemented
- ✅ Modular, secure, VM-friendly architecture
- ✅ Production components extracted from useragent_id-production
- ✅ MQTT broker with WebSocket support
- ✅ Enhanced Chrome launcher with automation flags
- ✅ AI-powered scraper with Playwright integration
- ✅ Health monitoring and graceful shutdown
- ✅ Docker containerization with security best practices
- ✅ Complete documentation and usage examples

## Integration Ready
This AI Scraper VM is designed to integrate with:
- FrankensteinDB (website intelligence storage)
- User Dashboard (UI and monitoring interface)  
- Browser Extensions (DOM manipulation and data extraction)
- AI Models (intelligent decision-making)

The system provides a solid foundation for building the complete AI scraping ecosystem.


---

## Dashboard Project Requirements

- **Repository**: ai-scraper-dashboard (separate from VM)
- **Purpose**: Human-AI collaborative dashboard for managing, monitoring, and optimizing intelligent web scraping VMs
- **Core Features**:
	- Real-time VM management and status monitoring
	- Website DNA intelligence viewer and editor
	- Task queue and scraping job manager
	- Human-AI teamwork interface (AI suggestions, strategy recommendations, collaborative editing)
	- Natural language interface for user requests
	- Business scenario support (competitive intelligence, inventory tracking, etc.)
- **Tech Stack**:
	- Electron + React + TypeScript (desktop app)
	- Tailwind CSS + Shadcn/ui (UI styling)
	- Zustand or Redux Toolkit (state management)
	- MQTT.js (WebSocket client for real-time communication)
	- OpenAI API or local LLM (AI features)
	- Recharts or Chart.js (data visualization)
	- SQLite (local) + PostgreSQL (cloud, via FrankensteinDB)
- **Integration Points**:
	- Connects to RunPod AI Scraper VMs via MQTT
	- Queries FrankensteinDB for website DNA and scraping history
	- Sends intelligent scraping requests and receives results in real time
	- Supports extension and cloud deployment

**See project root and GIT_READY.md for full dashboard structure and deployment sequence.**
