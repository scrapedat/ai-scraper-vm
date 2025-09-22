#!/usr/bin/env node

// FOXHOUND Environment Variable Manager
// Securely manages sensitive user data (credit cards, addresses, API keys, etc.)

const crypto = require('crypto');
const fs = require('fs').promises;
const path = require('path');

class EnvManager {
    constructor() {
        this.envFile = '.foxhound-env.json';
        this.backupFile = '.foxhound-env.backup.json';
        this.encryptionKey = this.getEncryptionKey();
        this.data = {};
    }

    async initialize() {
        console.log('🔒 Initializing FOXHOUND Environment Manager...');

        await this.loadData();
        await this.validateData();

        console.log('✅ Environment manager ready');
        console.log(`📊 Stored variables: ${this.getTotalVariables()}`);
        console.log(`👤 Users with data: ${Object.keys(this.data).length}\n`);
    }

    // Core data management
    async loadData() {
        try {
            const encryptedData = await fs.readFile(this.envFile, 'utf8');
            const decryptedData = this.decryptData(encryptedData);
            this.data = JSON.parse(decryptedData);
        } catch (error) {
            // File doesn't exist or is corrupted, start with empty data
            console.log('📝 Creating new environment data store');
            this.data = {};
            await this.saveData();
        }
    }

    async saveData() {
        const jsonData = JSON.stringify(this.data, null, 2);
        const encryptedData = this.encryptData(jsonData);

        // Create backup before saving
        try {
            await fs.copyFile(this.envFile, this.backupFile);
        } catch (error) {
            // Backup doesn't exist yet, that's fine
        }

        await fs.writeFile(this.envFile, encryptedData);
    }

    // User-specific data management
    async storeUserData(username, category, key, value) {
        if (!this.data[username]) {
            this.data[username] = {};
        }

        if (!this.data[username][category]) {
            this.data[username][category] = {};
        }

        // Encrypt sensitive values
        const encryptedValue = this.encryptData(JSON.stringify(value));

        this.data[username][category][key] = {
            value: encryptedValue,
            created: new Date().toISOString(),
            lastAccessed: new Date().toISOString(),
            accessCount: 0
        };

        await this.saveData();
        console.log(`💾 Data stored: ${username}.${category}.${key}`);
    }

    async getUserData(username, category, key) {
        if (!this.data[username] ||
            !this.data[username][category] ||
            !this.data[username][category][key]) {
            return null;
        }

        const item = this.data[username][category][key];

        // Update access tracking
        item.lastAccessed = new Date().toISOString();
        item.accessCount = (item.accessCount || 0) + 1;

        // Decrypt value
        const decryptedValue = JSON.parse(this.decryptData(item.value));

        await this.saveData();
        return decryptedValue;
    }

    async listUserData(username, category = null) {
        if (!this.data[username]) {
            return [];
        }

        const userData = this.data[username];
        const results = [];

        if (category) {
            if (userData[category]) {
                Object.entries(userData[category]).forEach(([key, item]) => {
                    results.push({
                        category,
                        key,
                        created: item.created,
                        lastAccessed: item.lastAccessed,
                        accessCount: item.accessCount || 0
                    });
                });
            }
        } else {
            // List all categories and keys
            Object.entries(userData).forEach(([cat, catData]) => {
                Object.entries(catData).forEach(([key, item]) => {
                    results.push({
                        category: cat,
                        key,
                        created: item.created,
                        lastAccessed: item.lastAccessed,
                        accessCount: item.accessCount || 0
                    });
                });
            });
        }

        return results;
    }

    async deleteUserData(username, category, key) {
        if (this.data[username] &&
            this.data[username][category] &&
            this.data[username][category][key]) {

            delete this.data[username][category][key];

            // Clean up empty categories
            if (Object.keys(this.data[username][category]).length === 0) {
                delete this.data[username][category];
            }

            await this.saveData();
            console.log(`🗑️ Data deleted: ${username}.${category}.${key}`);
            return true;
        }

        return false;
    }

    // Predefined categories for common data types
    async storeCreditCard(username, cardData) {
        // Validate card data structure
        const required = ['number', 'expiry', 'cvv', 'holderName'];
        const missing = required.filter(field => !cardData[field]);

        if (missing.length > 0) {
            throw new Error(`Missing required fields: ${missing.join(', ')}`);
        }

        // Mask card number for logging
        const maskedCard = {
            ...cardData,
            number: this.maskCardNumber(cardData.number)
        };

        await this.storeUserData(username, 'payment', 'credit_card', cardData);
        console.log(`💳 Credit card stored for ${username}: ${maskedCard.number}`);
    }

    async storeShippingAddress(username, addressData) {
        const required = ['street', 'city', 'state', 'zipCode', 'country'];
        const missing = required.filter(field => !addressData[field]);

        if (missing.length > 0) {
            throw new Error(`Missing required fields: ${missing.join(', ')}`);
        }

        await this.storeUserData(username, 'shipping', 'address', addressData);
        console.log(`📦 Shipping address stored for ${username}`);
    }

    async storeLoginCredentials(username, service, credentials) {
        const required = ['username', 'password'];
        const missing = required.filter(field => !credentials[field]);

        if (missing.length > 0) {
            throw new Error(`Missing required fields: ${missing.join(', ')}`);
        }

        await this.storeUserData(username, 'credentials', service, credentials);
        console.log(`🔑 Login credentials stored for ${username}: ${service}`);
    }

    async storeAPIKey(username, service, apiKey) {
        await this.storeUserData(username, 'api_keys', service, { apiKey });
        console.log(`🔑 API key stored for ${username}: ${service}`);
    }

    // Utility methods
    maskCardNumber(cardNumber) {
        const cleaned = cardNumber.replace(/\D/g, '');
        if (cleaned.length < 4) return cleaned;
        return '****-****-****-' + cleaned.slice(-4);
    }

    getTotalVariables() {
        let total = 0;
        Object.values(this.data).forEach(userData => {
            Object.values(userData).forEach(categoryData => {
                total += Object.keys(categoryData).length;
            });
        });
        return total;
    }

    // Encryption/Decryption
    getEncryptionKey() {
        // Use environment variable or generate a default key
        const keySource = process.env.FOXHOUND_ENV_KEY || 'foxhound-environment-encryption-key-32-chars';
        return crypto.createHash('sha256').update(keySource).digest();
    }

    encryptData(data) {
        const algorithm = 'aes-256-cbc';
        const key = this.getEncryptionKey();
        const iv = crypto.randomBytes(16);

        const cipher = crypto.createCipheriv(algorithm, key, iv);
        let encrypted = cipher.update(data, 'utf8', 'hex');
        encrypted += cipher.final('hex');

        return JSON.stringify({
            encrypted,
            iv: iv.toString('hex')
        });
    }

    decryptData(encryptedJson) {
        const { encrypted, iv } = JSON.parse(encryptedJson);
        const algorithm = 'aes-256-cbc';
        const key = this.getEncryptionKey();

        const decipher = crypto.createDecipheriv(algorithm, key, Buffer.from(iv, 'hex'));
        let decrypted = decipher.update(encrypted, 'hex', 'utf8');
        decrypted += decipher.final('utf8');

        return decrypted;
    }

    // Data validation and security
    async validateData() {
        const issues = [];

        // Check for corrupted data
        Object.entries(this.data).forEach(([username, userData]) => {
            Object.entries(userData).forEach(([category, categoryData]) => {
                Object.entries(categoryData).forEach(([key, item]) => {
                    try {
                        // Try to decrypt each item
                        this.decryptData(item.value);
                    } catch (error) {
                        issues.push(`Corrupted data: ${username}.${category}.${key}`);
                    }
                });
            });
        });

        if (issues.length > 0) {
            console.log('⚠️ Data validation issues found:');
            issues.forEach(issue => console.log(`   ${issue}`));
            console.log('💡 Consider restoring from backup or cleaning corrupted data');
        } else {
            console.log('✅ All stored data is valid and accessible');
        }

        return issues;
    }

    // Backup and restore
    async createBackup() {
        const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
        const backupFile = `.foxhound-env-backup-${timestamp}.json`;

        try {
            await fs.copyFile(this.envFile, backupFile);
            console.log(`💾 Backup created: ${backupFile}`);
            return backupFile;
        } catch (error) {
            console.error('❌ Backup failed:', error.message);
            return null;
        }
    }

    async restoreFromBackup(backupFile) {
        try {
            // Validate backup file exists
            await fs.access(backupFile);

            // Create backup of current file
            await this.createBackup();

            // Restore from backup
            await fs.copyFile(backupFile, this.envFile);

            // Reload data
            await this.loadData();

            console.log(`🔄 Restored from backup: ${backupFile}`);
            return true;
        } catch (error) {
            console.error('❌ Restore failed:', error.message);
            return false;
        }
    }

    // Export/Import (for migration)
    async exportData(username = null) {
        let exportData = this.data;

        if (username) {
            exportData = { [username]: this.data[username] || {} };
        }

        const exportFile = `foxhound-env-export-${Date.now()}.json`;
        await fs.writeFile(exportFile, JSON.stringify(exportData, null, 2));

        console.log(`📤 Data exported to: ${exportFile}`);
        return exportFile;
    }

    async importData(importFile, username = null) {
        try {
            const importData = JSON.parse(await fs.readFile(importFile, 'utf8'));

            if (username) {
                // Import for specific user
                if (!this.data[username]) {
                    this.data[username] = {};
                }
                Object.assign(this.data[username], importData);
            } else {
                // Full import
                Object.assign(this.data, importData);
            }

            await this.saveData();
            console.log(`📥 Data imported from: ${importFile}`);
            return true;
        } catch (error) {
            console.error('❌ Import failed:', error.message);
            return false;
        }
    }
}

// CLI interface
if (require.main === module) {
    const env = new EnvManager();
    const command = process.argv[2];
    const args = process.argv.slice(3);

    (async () => {
        await env.initialize();

        switch (command) {
            case 'store-card':
                if (args.length < 2) {
                    console.log('Usage: node env-manager.js store-card <username> <card-json>');
                    console.log('Example: node env-manager.js store-card snake \'{"number":"4111111111111111","expiry":"12/25","cvv":"123","holderName":"John Doe"}\'');
                    process.exit(1);
                }
                try {
                    const cardData = JSON.parse(args[1]);
                    await env.storeCreditCard(args[0], cardData);
                    console.log('✅ Credit card stored securely');
                } catch (error) {
                    console.error('❌ Error:', error.message);
                }
                break;

            case 'store-address':
                if (args.length < 2) {
                    console.log('Usage: node env-manager.js store-address <username> <address-json>');
                    console.log('Example: node env-manager.js store-address snake \'{"street":"123 Main St","city":"Anytown","state":"CA","zipCode":"12345","country":"USA"}\'');
                    process.exit(1);
                }
                try {
                    const addressData = JSON.parse(args[1]);
                    await env.storeShippingAddress(args[0], addressData);
                    console.log('✅ Shipping address stored securely');
                } catch (error) {
                    console.error('❌ Error:', error.message);
                }
                break;

            case 'store-credentials':
                if (args.length < 4) {
                    console.log('Usage: node env-manager.js store-credentials <username> <service> <login-username> <password>');
                    console.log('Example: node env-manager.js store-credentials snake amazon john@example.com mypassword');
                    process.exit(1);
                }
                try {
                    const credentials = {
                        username: args[2],
                        password: args[3]
                    };
                    await env.storeLoginCredentials(args[0], args[1], credentials);
                    console.log('✅ Login credentials stored securely');
                } catch (error) {
                    console.error('❌ Error:', error.message);
                }
                break;

            case 'get':
                if (args.length < 3) {
                    console.log('Usage: node env-manager.js get <username> <category> <key>');
                    process.exit(1);
                }
                try {
                    const value = await env.getUserData(args[0], args[1], args[2]);
                    if (value) {
                        console.log('📋 Retrieved data:', JSON.stringify(value, null, 2));
                    } else {
                        console.log('❌ Data not found');
                    }
                } catch (error) {
                    console.error('❌ Error:', error.message);
                }
                break;

            case 'list':
                if (args.length < 1) {
                    console.log('Usage: node env-manager.js list <username> [category]');
                    process.exit(1);
                }
                try {
                    const items = await env.listUserData(args[0], args[1]);
                    if (items.length === 0) {
                        console.log('📭 No data found');
                    } else {
                        console.log('📋 Stored data:');
                        items.forEach(item => {
                            console.log(`   ${item.category}.${item.key} (${item.lastAccessed})`);
                        });
                    }
                } catch (error) {
                    console.error('❌ Error:', error.message);
                }
                break;

            case 'backup':
                await env.createBackup();
                break;

            case 'export':
                if (args.length > 0) {
                    await env.exportData(args[0]);
                } else {
                    await env.exportData();
                }
                break;

            default:
                console.log('FOXHOUND Environment Manager');
                console.log('=============================');
                console.log('Commands:');
                console.log('  store-card <user> <json>     - Store credit card');
                console.log('  store-address <user> <json>  - Store shipping address');
                console.log('  store-credentials <user> <service> <username> <password> - Store login');
                console.log('  get <user> <category> <key>  - Retrieve data');
                console.log('  list <user> [category]       - List stored data');
                console.log('  backup                       - Create backup');
                console.log('  export [user]                - Export data');
                console.log('');
                console.log('Categories: payment, shipping, credentials, api_keys, general');
        }
    })().catch(console.error);
}

module.exports = EnvManager;