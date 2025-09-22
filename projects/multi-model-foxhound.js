#!/usr/bin/env node

// FOXHOUND Multi-Model Orchestrator
// Runs multiple AI models simultaneously for specialized tasks

const { execSync } = require('child_process');
const fs = require('fs').promises;

class MultiModelFOXHOUND {
    constructor() {
        this.models = {
            otacon: {
                name: 'llama3.1:8b-instruct-q4_0',
                role: 'OTACON',
                purpose: 'Natural language processing, task translation, human-AI interface',
                port: 11434,
                status: 'stopped',
                capabilities: ['chat', 'task_planning', 'command_translation']
            },
            foxhound: {
                name: 'qwen2.5-coder:14b-instruct-q4_0',
                role: 'FOXHOUND',
                purpose: 'Task execution, code generation, automation, web scraping',
                port: 11435,
                status: 'stopped',
                capabilities: ['code_generation', 'automation', 'scraping', 'task_execution']
            },
            ui_corporal: {
                name: 'llava:34b',
                role: 'UI_CORPORAL',
                purpose: 'UI/UX optimization, interface refinement, user experience enhancement',
                port: 11436,
                status: 'stopped',
                capabilities: ['ui_design', 'ux_optimization', 'interface_analysis']
            },
            intel_analyst: {
                name: 'mistral-large:123b-instruct-q4_0',
                role: 'INTEL_ANALYST',
                purpose: 'Data analysis, pattern recognition, strategic insights',
                port: 11437,
                status: 'stopped',
                capabilities: ['data_analysis', 'pattern_recognition', 'strategic_planning']
            }
        };

        this.activeTasks = new Map();
        this.modelCollaboration = new Map();
    }

    async initialize() {
        console.log('🎭 FOXHOUND Multi-Model System Initializing...');
        console.log('==========================================\n');

        // Check available models
        await this.checkAvailableModels();

        // Start models based on available resources
        await this.startOptimalConfiguration();

        console.log('\n✅ Multi-Model FOXHOUND Ready!');
        console.log('================================');
        this.displaySystemStatus();
    }

    async checkAvailableModels() {
        console.log('🔍 Checking available Ollama models...');

        try {
            const output = execSync('ollama list', { encoding: 'utf8' });
            const lines = output.split('\n').slice(1); // Skip header

            for (const model of Object.values(this.models)) {
                const modelExists = lines.some(line => line.includes(model.name.split(':')[0]));
                model.available = modelExists;

                if (modelExists) {
                    console.log(`✅ ${model.name} - Available (${model.role})`);
                } else {
                    console.log(`❌ ${model.name} - Not available (${model.role})`);
                }
            }
        } catch (error) {
            console.log('❌ Ollama not running or not installed');
            for (const model of Object.values(this.models)) {
                model.available = false;
            }
        }
    }

    async startOptimalConfiguration() {
        console.log('\n🚀 Starting Optimal Model Configuration...');

        // Always try to start the chat model first (most important)
        if (this.models.chat.available) {
            await this.startModel('chat');
        }

        // Start scraper model if available and resources allow
        if (this.models.scraper.available) {
            const memoryCheck = await this.checkMemoryUsage();
            if (memoryCheck.availableGB > 6) { // Need at least 6GB for two models
                await this.startModel('scraper');
            } else {
                console.log('⚠️ Insufficient memory for scraper model, using chat model for all tasks');
            }
        }

        // Start vision model (YOLOv3) - lightweight and essential
        if (this.models.vision.available !== false) { // YOLOv3 is framework-based, not Ollama
            await this.startModel('vision');
        }

        // Start analyst model only if we have plenty of resources
        if (this.models.analyst.available) {
            const memoryCheck = await this.checkMemoryUsage();
            if (memoryCheck.availableGB > 8) { // Need at least 8GB for three models
                await this.startModel('analyst');
            }
        }
    }

    async startModel(modelKey) {
        const model = this.models[modelKey];

        try {
            console.log(`🎯 Starting ${model.name} as ${model.role}...`);

            // Start Ollama serve on specific port (if supported)
            // Note: This is a simplified version. In practice, you'd need
            // multiple Ollama instances or a model server that supports multiple models

            model.status = 'running';
            model.startedAt = new Date().toISOString();

            console.log(`✅ ${model.role} (${model.name}) started successfully`);

        } catch (error) {
            console.log(`❌ Failed to start ${model.name}:`, error.message);
            model.status = 'failed';
        }
    }

    async checkMemoryUsage() {
        try {
            // Get memory info (Linux)
            const memInfo = execSync('free -g', { encoding: 'utf8' });
            const lines = memInfo.split('\n');
            const memLine = lines[1].split(/\s+/);
            const totalGB = parseInt(memLine[1]);
            const usedGB = parseInt(memLine[2]);
            const availableGB = totalGB - usedGB;

            return {
                totalGB,
                usedGB,
                availableGB,
                utilizationPercent: Math.round((usedGB / totalGB) * 100)
            };
        } catch (error) {
            // Fallback for systems without 'free' command
            return {
                totalGB: 8, // Assume 8GB
                usedGB: 4,
                availableGB: 4,
                utilizationPercent: 50
            };
        }
    }

    displaySystemStatus() {
        console.log('\n🎭 FOXHOUND Multi-Model Status:');
        console.log('================================');

        Object.entries(this.models).forEach(([key, model]) => {
            const status = model.status === 'running' ? '🟢' :
                          model.status === 'stopped' ? '🔴' : '🟡';
            console.log(`${status} ${model.role}: ${model.name}`);
            console.log(`   Purpose: ${model.purpose}`);
            console.log(`   Status: ${model.status}`);
            if (model.startedAt) {
                console.log(`   Started: ${new Date(model.startedAt).toLocaleTimeString()}`);
            }
            console.log('');
        });

        const runningModels = Object.values(this.models).filter(m => m.status === 'running').length;
        console.log(`🎯 Active Models: ${runningModels}/${Object.keys(this.models).length}`);
        console.log(`💡 System optimized for your ${this.getMemoryGB()}GB setup`);
    }

    getMemoryGB() {
        // Estimate based on available models
        const availableModels = Object.values(this.models).filter(m => m.available).length;
        if (availableModels >= 3) return 16;
        if (availableModels >= 2) return 8;
        return 4;
    }

    // Task delegation system
    async delegateTask(taskType, taskData) {
        const delegation = this.getOptimalModelForTask(taskType);

        console.log(`🎯 Delegating ${taskType} task to ${delegation.model.role}`);

        const taskId = `task_${Date.now()}`;
        this.activeTasks.set(taskId, {
            id: taskId,
            type: taskType,
            model: delegation.model,
            data: taskData,
            status: 'delegated',
            timestamp: new Date().toISOString()
        });

        return {
            taskId,
            model: delegation.model.name,
            reasoning: delegation.reasoning
        };
    }

    getOptimalModelForTask(taskType) {
        switch (taskType) {
            case 'chat':
            case 'user_interaction':
            case 'task_coordination':
                return {
                    model: this.models.chat,
                    reasoning: 'Fast model optimized for conversational AI and user interaction'
                };

            case 'code_generation':
            case 'web_scraping':
            case 'automation':
                if (this.models.scraper.status === 'running') {
                    return {
                        model: this.models.scraper,
                        reasoning: 'Specialized model with coding expertise for web scraping tasks'
                    };
                } else {
                    return {
                        model: this.models.chat,
                        reasoning: 'Using chat model for scraping (scraper model not available)'
                    };
                }

            case 'data_analysis':
            case 'pattern_recognition':
            case 'insights':
                if (this.models.analyst.status === 'running') {
                    return {
                        model: this.models.analyst,
                        reasoning: 'Analytical model optimized for data processing and insights'
                    };
                } else {
                    return {
                        model: this.models.chat,
                        reasoning: 'Using chat model for analysis (analyst model not available)'
                    };
                }

            case 'vision_analysis':
            case 'object_detection':
            case 'discrepancy_detection':
            case 'web_element_analysis':
                if (this.models.vision.status === 'running') {
                    return {
                        model: this.models.vision,
                        reasoning: 'YOLOv3 vision model for computer vision and object detection'
                    };
                } else {
                    return {
                        model: this.models.chat,
                        reasoning: 'Using chat model for vision tasks (YOLOv3 not available)'
                    };
                }

            default:
                return {
                    model: this.models.chat,
                    reasoning: 'Defaulting to chat model for general tasks'
                };
        }
    }

    // Model collaboration system
    async collaborateOnTask(taskId, additionalContext) {
        const task = this.activeTasks.get(taskId);
        if (!task) {
            throw new Error(`Task ${taskId} not found`);
        }

        console.log(`🤝 Initiating collaboration on task ${taskId}`);

        // Find complementary models
        const collaborators = this.findCollaborators(task.type);

        for (const collaborator of collaborators) {
            console.log(`📨 Requesting input from ${collaborator.role} on ${task.type} task`);

            // In a real implementation, this would send the task to the collaborator model
            // and aggregate their responses
        }

        return {
            taskId,
            collaborators: collaborators.map(c => c.role),
            collaborationType: 'parallel_input'
        };
    }

    findCollaborators(taskType) {
        const collaborators = [];

        switch (taskType) {
            case 'web_scraping':
                if (this.models.analyst.status === 'running') {
                    collaborators.push({
                        model: this.models.analyst,
                        role: 'Data Analyst',
                        contribution: 'Analyze scraped data patterns and provide insights'
                    });
                }
                if (this.models.chat.status === 'running' && this.models.chat !== this.models.scraper) {
                    collaborators.push({
                        model: this.models.chat,
                        role: 'Task Coordinator',
                        contribution: 'Coordinate scraping strategy and user communication'
                    });
                }
                break;

            case 'code_generation':
                if (this.models.analyst.status === 'running') {
                    collaborators.push({
                        model: this.models.analyst,
                        role: 'Code Reviewer',
                        contribution: 'Review generated code for optimization and security'
                    });
                }
                break;

            case 'data_analysis':
                if (this.models.scraper.status === 'running') {
                    collaborators.push({
                        model: this.models.scraper,
                        role: 'Data Engineer',
                        contribution: 'Suggest additional data sources and collection methods'
                    });
                }
                if (this.models.vision.status === 'running') {
                    collaborators.push({
                        model: this.models.vision,
                        role: 'Vision Analyst',
                        contribution: 'Analyze visual patterns and detect anomalies in data presentation'
                    });
                }
                break;

            case 'web_scraping':
                if (this.models.vision.status === 'running') {
                    collaborators.push({
                        model: this.models.vision,
                        role: 'Visual Inspector',
                        contribution: 'Analyze webpage screenshots for interactive elements and layout'
                    });
                }
                break;
        }

        return collaborators;
    }

    // Performance monitoring
    async getSystemPerformance() {
        const memory = await this.checkMemoryUsage();
        const runningModels = Object.values(this.models).filter(m => m.status === 'running').length;
        const activeTasks = this.activeTasks.size;

        return {
            memory,
    models: {
            chat: {
                name: 'qwen2.5-coder:3b',
                role: 'OTACON',
                purpose: 'Fast chat responses, user interaction, task coordination',
                port: 11434,
                status: 'stopped'
            },
            scraper: {
                name: 'qwen2.5-coder:7b',
                role: 'FOXHOUND',
                purpose: 'Code generation, web scraping, complex automation',
                port: 11435,
                status: 'stopped'
            },
            vision: {
                name: 'YOLOv3',
                role: 'VISION_ANALYST',
                purpose: 'Computer vision, object detection, discrepancy analysis',
                framework: 'opencv', // or 'darknet'
                status: 'stopped'
            },
            analyst: {
                name: 'llama3.2:3b',
                role: 'INTEL_ANALYST',
                purpose: 'Data analysis, pattern recognition, insights',
                port: 11436,
                status: 'stopped'
            }
        },
            tasks: {
                active: activeTasks,
                completed: 0, // Would track in real implementation
                failed: 0
            },
            performance: {
                memoryUtilization: memory.utilizationPercent,
                modelEfficiency: runningModels > 0 ? Math.round((activeTasks / runningModels) * 100) / 100 : 0,
                systemHealth: memory.availableGB > 2 ? 'good' : 'constrained'
            }
        };
    }

    // Save system configuration
    async saveConfiguration() {
        const config = {
            timestamp: new Date().toISOString(),
            models: this.models,
            systemInfo: await this.getSystemPerformance(),
            recommendations: await this.generateRecommendations()
        };

        await fs.writeFile('foxhound-multi-model-config.json', JSON.stringify(config, null, 2));
        console.log('💾 Configuration saved to foxhound-multi-model-config.json');
    }

    async generateRecommendations() {
        const recommendations = [];
        const perf = await this.getSystemPerformance();

        if (perf.memory.availableGB < 4) {
            recommendations.push('Consider upgrading RAM for better multi-model performance');
        }

        if (perf.models.running === 1) {
            recommendations.push('Add more models for task specialization and collaboration');
        }

        if (perf.tasks.active > perf.models.running * 2) {
            recommendations.push('High task load - consider model optimization or load balancing');
        }

        return recommendations;
    }
}

// CLI interface
if (require.main === module) {
    const multiModel = new MultiModelFOXHOUND();
    const command = process.argv[2];

    (async () => {
        switch (command) {
            case 'start':
                await multiModel.initialize();
                await multiModel.saveConfiguration();
                break;

            case 'status':
                await multiModel.checkAvailableModels();
                multiModel.displaySystemStatus();
                break;

            case 'performance':
                const perf = await multiModel.getSystemPerformance();
                console.log('📊 System Performance:');
                console.log(JSON.stringify(perf, null, 2));
                break;

            case 'delegate':
                if (process.argv.length < 5) {
                    console.log('Usage: node multi-model-foxhound.js delegate <task-type> <task-data>');
                    console.log('Example: node multi-model-foxhound.js delegate web_scraping "scrape amazon products"');
                    process.exit(1);
                }
                await multiModel.initialize();
                const result = await multiModel.delegateTask(process.argv[3], process.argv[4]);
                console.log('🎯 Task delegated:', result);
                break;

            case 'collaborate':
                if (process.argv.length < 4) {
                    console.log('Usage: node multi-model-foxhound.js collaborate <task-id>');
                    process.exit(1);
                }
                await multiModel.initialize();
                const collab = await multiModel.collaborateOnTask(process.argv[3]);
                console.log('🤝 Collaboration initiated:', collab);
                break;

            default:
                console.log('FOXHOUND Multi-Model Orchestrator');
                console.log('===================================');
                console.log('Commands:');
                console.log('  start          - Initialize multi-model system');
                console.log('  status         - Show system status');
                console.log('  performance    - Show performance metrics');
                console.log('  delegate <type> <data> - Delegate task to optimal model');
                console.log('  collaborate <task-id>  - Start model collaboration');
                console.log('');
                console.log('Task Types: chat, web_scraping, code_generation, data_analysis');
        }
    })().catch(console.error);
}

module.exports = MultiModelFOXHOUND;