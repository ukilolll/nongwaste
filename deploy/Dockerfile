# Use the official nginx image as base
FROM nginx:alpine

# Remove the default nginx configuration
RUN rm /etc/nginx/conf.d/default.conf

# Copy custom nginx configuration
COPY nginx.conf /etc/nginx/conf.d/

# Copy your HTML file to the nginx html directory
COPY ../frontend/index.html /usr/share/nginx/html/

# Expose port 3001 (Cloud Run requirement)
EXPOSE 3001

# Start nginx
CMD ["nginx", "-g", "daemon off;"]