const aedes = require('aedes')();
const net = require('net');
const ws = require('websocket-stream');
const http = require('http');
const axios = require('axios');
const fs = require('fs');
const path = require('path');

const PERMISSIONS_FILE = 'client_permissions.json';
const PUBLISH_API_KEY = 'b63e4baafd92c9e03f888927d8741d59';
const AUTH_URL = 'https://auth.minnwx.com/verify';
const MAX_UPLOAD_SIZE = 1024 * 1024;
const UPLOAD_TIMEOUT = 30000;

const authenticatedClients = new Map();

const activeUploaders = new Map();

function loadPermissions() {
  try {
    if (fs.existsSync(PERMISSIONS_FILE)) {
      const data = fs.readFileSync(PERMISSIONS_FILE, 'utf8');
      const perms = JSON.parse(data);
      console.log(`Loaded permissions for ${Object.keys(perms).length} clients`);
      return perms;
    }
  } catch (err) {
    console.error('Error loading permissions:', err);
  }
  return {};
}

function savePermissions(permissions) {
  try {
    fs.writeFileSync(PERMISSIONS_FILE, JSON.stringify(permissions, null, 2));
    console.log('Permissions saved');
  } catch (err) {
    console.error('Error saving permissions:', err);
  }
}

let permissions = loadPermissions();

async function authenticate(username, password) {
  permissions = loadPermissions();
  const authPayload = username
    ? { username, password: password || '', level: 'api/wx' }
    : { apiKey: password || '', level: 'api/wx' };
  
  const clientKey = username || password;
  
  try {
    const response = await axios.post(AUTH_URL, authPayload, {
      timeout: 5000
    });
    
    if (response.status === 200) {
      console.log(`Authentication successful for: ${username || 'API Key'}`);
      return { success: true, clientKey, username, apiKey: username ? null : password };
    } else {
      console.warn(`Authentication failed: ${response.status}`);
      return { success: false };
    }
  } catch (err) {
    console.error('Authentication error:', err.message);
    return { success: false };
  }
}

aedes.authenticate = async function(client, username, password, callback) {
  const user = username ? username.toString() : '';
  const pass = password ? password.toString() : '';
  
  const result = await authenticate(user, pass);
  
  if (result.success) {
    authenticatedClients.set(client.id, {
      username: result.username,
      apiKey: result.apiKey,
      clientKey: result.clientKey
    });
    callback(null, true);
  } else {
    console.warn(`Authentication failed for client ${client.id}`);
    callback(new Error('Authentication failed'), false);
  }
};

aedes.authorizePublish = function(client, packet, callback) {
  const clientInfo = authenticatedClients.get(client.id);
  
  if (!clientInfo) {
    console.warn(`Unauthorized publish attempt from ${client.id}`);
    return callback(new Error('Not authenticated'));
  }
  
  if (clientInfo.apiKey === PUBLISH_API_KEY) {
    console.log(`Publish allowed for client ${client.id} to topic: ${packet.topic}`);
    callback(null);
  } else {
    if(packet.topic.startsWith("uploads/")) {
      console.log(`Publish allowed for client ${client.id} to topic: ${packet.topic}`);
    callback(null);
    } else {
    console.warn(`Publish denied for client ${client.id} to topic: ${packet.topic}`);
    callback(new Error('Publish not authorized'));
    }
  }
};

aedes.authorizeSubscribe = function(client, subscription, callback) {
  const clientInfo = authenticatedClients.get(client.id);
  
  if (!clientInfo) {
    console.warn(`Unauthorized subscribe attempt from ${client.id}`);
    return callback(new Error('Not authenticated'));
  }
  
  const clientKey = clientInfo.clientKey;
  const topic = subscription.topic;

  // Allow API key clients to subscribe broadly to uploads/* and wxsxl/*
  if (clientInfo.apiKey === PUBLISH_API_KEY) {
    if (topic.startsWith('uploads/') || topic.startsWith('wxsxl/')) {
      console.log(`Subscribe allowed (api-key) for ${clientKey} to topic: ${topic}`);
      return callback(null, subscription);
    }
  }
  
  if (!permissions[clientKey]) {
    permissions[clientKey] = [topic];
    savePermissions(permissions);
    console.log(`Client ${clientKey} locked to topic: ${topic}`);
    callback(null, subscription);
  } else {
    const allowedTopics = permissions[clientKey];
    if (allowedTopics.includes(topic)) {
      console.log(`Subscribe allowed for ${clientKey} to topic: ${topic}`);
      callback(null, subscription);
    } else {
      console.warn(`Subscribe denied for ${clientKey} to topic: ${topic}. Allowed: ${allowedTopics}`);
      callback(null, subscription);
      //callback(new Error('Subscribe not authorized'));
    }
  }
};

aedes.on('client', function(client) {
  console.log(`Client connected: ${client.id}`);
});

aedes.on('clientDisconnect', function(client) {
  console.log(`Client disconnected: ${client.id}`);
  authenticatedClients.delete(client.id);
});

aedes.on('publish', function(packet, client) {
  if (client) {
    console.log(`Message from ${client.id} on topic ${packet.topic}`);
  }
});

const tcpServer = net.createServer(aedes.handle);
tcpServer.listen(1883, function() {
  console.log('MQTT TCP server listening on port 1883');
});

const httpServer = http.createServer();
ws.createServer({ server: httpServer }, aedes.handle);
httpServer.listen(8080, function() {
  console.log('MQTT WebSocket server listening on port 8080');
});

console.log('');
console.log('MQTT Broker started');
console.log(`Authentication endpoint: ${AUTH_URL}`);
console.log(`Publish API key: ${PUBLISH_API_KEY}`);
console.log('');

process.on('SIGINT', function() {
  console.log('\nShutting down broker...');
  aedes.close(function() {
    tcpServer.close();
    httpServer.close();
    process.exit(0);
  });
});