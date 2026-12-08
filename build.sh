#!/bin/bash
set -e

echo "=== Building Frontend ==="
cd frontend

echo "Installing Node.js dependencies..."
npm install

echo "Building Vue.js application..."
npm run build

echo "Removing node_modules to keep them out of the final container image..."
rm -rf node_modules

echo "Frontend build completed successfully!"
cd ..

# Remove any node_modules at the root level as well
rm -rf node_modules
