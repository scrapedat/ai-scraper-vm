#!/bin/bash

# FOXHOUND Security Setup Script
# Initializes authentication and environment management systems

echo "🔐 FOXHOUND Security Setup"
echo "=========================="
echo ""

# Create default user
echo "👤 Creating default user..."
node auth-manager.js setup

echo ""
echo "💾 Setting up environment management..."
echo "Default encryption key will be used (set FOXHOUND_ENCRYPTION_KEY env var for custom key)"

echo ""
echo "📋 Setup Complete!"
echo "=================="
echo ""
echo "🔑 Default Login:"
echo "   Username: snake"
echo "   Password: foxhound2024"
echo ""
echo "⚠️  IMPORTANT: Change the default password immediately!"
echo ""
echo "🛠️  Available Commands:"
echo "   node auth-manager.js --help"
echo "   node env-manager.js --help"
echo ""
echo "🔒 Security Features:"
echo "   • Encrypted password storage (bcrypt)"
echo "   • AES-256-GCM encrypted sensitive data"
echo "   • Session management with timeouts"
echo "   • Secure credential storage"
echo "   • Environment variable management"
echo ""
echo "📁 Files Created:"
echo "   .foxhound-users.json (encrypted user data)"
echo "   .foxhound-sessions.json (session data)"
echo "   .foxhound-env.json (encrypted environment data)"
echo ""
echo "🚀 Ready for secure FOXHOUND operations!"