#!/bin/sh

# Generate runtime config for Vite
# This script runs at container startup to inject environment variables

cat > /usr/share/nginx/html/config.js << EOF
window.ENV = {
  VITE_API_URL: '${VITE_API_URL}'
};
EOF

echo "Generated config.js with VITE_API_URL=${VITE_API_URL}"
