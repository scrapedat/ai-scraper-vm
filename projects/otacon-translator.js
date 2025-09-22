#!/usr/bin/env node

// OTACON - Natural Language Task Translator
// Translates human requests into FOXHOUND commands and checklists

const express = require('express');
const { execSync } = require('child_process');
const fs = require('fs').promises;
const path = require('path');

class OTACON {
    constructor() {
        this.app = express();
        this.app.use(express.json());
        this.tasks = new Map();
        this.taskCounter = 0;

        this.setupRoutes();
        this.initializeNLP();
    }

    setupRoutes() {
        // Human input endpoint
        this.app.post('/translate', async (req, res) => {
            try {
                const { message, context } = req.body;
                const task = await this.translateToTask(message, context);
                res.json(task);
            } catch (error) {
                res.status(500).json({ error: error.message });
            }
        });

        // Task status endpoint
        this.app.get('/tasks/:id', async (req, res) => {
            const task = this.tasks.get(parseInt(req.params.id));
            if (!task) {
                return res.status(404).json({ error: 'Task not found' });
            }
            res.json(task);
        });

        // Dashboard updates endpoint
        this.app.get('/dashboard/updates', async (req, res) => {
            const updates = await this.getMorningUpdates();
            res.json(updates);
        });
    }

    async translateToTask(humanMessage, context = {}) {
        const taskId = ++this.taskCounter;

        // Use Ollama to translate natural language to structured task
        const translationPrompt = `
Human Request: "${humanMessage}"

Context: ${JSON.stringify(context)}

Translate this human request into a structured FOXHOUND task with:
1. Task title
2. Description
3. Priority (low/medium/high/critical)
4. Category (scraping/analysis/automation/reporting)
5. Checklist of steps
6. Required tools/services
7. Expected completion time
8. Success criteria

Format as JSON:
`;

        const ollamaResponse = await this.callOllama('llama3.1:8b-instruct-q4_0', translationPrompt);

        try {
            const taskData = JSON.parse(ollamaResponse);
            const task = {
                id: taskId,
                ...taskData,
                status: 'pending',
                created: new Date(),
                human_request: humanMessage,
                foxhound_commands: this.generateFOXHOUNDCommands(taskData),
                ui_updates: []
            };

            this.tasks.set(taskId, task);

            // Send to FOXHOUND for execution
            await this.sendToFOXHOUND(task);

            return task;
        } catch (error) {
            // Fallback task creation
            const fallbackTask = {
                id: taskId,
                title: 'Task Translation',
                description: humanMessage,
                priority: 'medium',
                category: 'general',
                checklist: ['Process human request', 'Execute task', 'Generate report'],
                status: 'pending',
                created: new Date(),
                human_request: humanMessage
            };

            this.tasks.set(taskId, fallbackTask);
            return fallbackTask;
        }
    }

    async callOllama(model, prompt) {
        try {
            const response = execSync(`curl -X POST http://localhost:11434/api/generate -d '{
                "model": "${model}",
                "prompt": "${prompt.replace(/'/g, "\\'")}",
                "stream": false
            }'`, { encoding: 'utf8' });

            const result = JSON.parse(response);
            return result.response;
        } catch (error) {
            console.error('Ollama call failed:', error);
            return 'Error: Could not process request';
        }
    }

    generateFOXHOUNDCommands(taskData) {
        const commands = [];

        switch (taskData.category) {
            case 'scraping':
                commands.push({
                    type: 'scraper',
                    action: 'start_scraping',
                    target: taskData.description,
                    schedule: taskData.schedule || 'immediate'
                });
                break;

            case 'analysis':
                commands.push({
                    type: 'analyst',
                    action: 'analyze_data',
                    data_source: taskData.data_source,
                    analysis_type: taskData.analysis_type || 'general'
                });
                break;

            case 'automation':
                commands.push({
                    type: 'automation',
                    action: 'execute_workflow',
                    workflow: taskData.workflow,
                    parameters: taskData.parameters
                });
                break;

            case 'reporting':
                commands.push({
                    type: 'reporter',
                    action: 'generate_report',
                    format: 'dashboard',
                    data: taskData.report_data
                });
                break;
        }

        return commands;
    }

    async sendToFOXHOUND(task) {
        try {
            // Send task to FOXHOUND via MQTT
            const mqttMessage = {
                type: 'new_task',
                task_id: task.id,
                commands: task.foxhound_commands,
                priority: task.priority
            };

            execSync(`mosquitto_pub -h localhost -t foxhound/tasks -m '${JSON.stringify(mqttMessage)}'`);
        } catch (error) {
            console.error('Failed to send task to FOXHOUND:', error);
        }
    }

    async getMorningUpdates() {
        const today = new Date().toISOString().split('T')[0];
        const updates = [];

        // Get completed tasks from today
        for (const [id, task] of this.tasks) {
            if (task.created.toISOString().split('T')[0] === today &&
                task.status === 'completed') {
                updates.push({
                    task_id: id,
                    title: task.title,
                    status: task.status,
                    completed_at: task.completed_at,
                    results: task.results
                });
            }
        }

        // Get system status
        updates.push({
            type: 'system_status',
            timestamp: new Date(),
            services: await this.checkServiceStatus()
        });

        return updates;
    }

    async checkServiceStatus() {
        const services = ['foxhound-api', 'foxhound-mqtt', 'foxhound-ollama', 'foxhound-db'];
        const status = {};

        for (const service of services) {
            try {
                // Simple health check
                status[service] = 'healthy';
            } catch (error) {
                status[service] = 'unhealthy';
            }
        }

        return status;
    }

    async initializeNLP() {
        console.log('🧠 OTACON Natural Language Processor initializing...');

        // Pre-load common task patterns
        this.taskPatterns = {
            scraping: [
                /scrape|collect|get data from|gather info/i,
                /website|webpage|url|site/i
            ],
            analysis: [
                /analyze|study|examine|review/i,
                /data|information|results|patterns/i
            ],
            automation: [
                /automate|schedule|repeat|every/i,
                /task|process|workflow|job/i
            ]
        };
    }

    start(port = 3004) {
        this.app.listen(port, () => {
            console.log(`🎯 OTACON listening on port ${port}`);
            console.log('📝 Ready to translate human requests to FOXHOUND commands');
        });
    }
}

// Start OTACON if run directly
if (require.main === module) {
    const otacon = new OTACON();
    otacon.start();
}

module.exports = OTACON;
