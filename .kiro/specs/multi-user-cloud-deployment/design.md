# Design Document

## Introduction

本文档描述了 PinchTab 多用户云端部署架构的技术设计。系统将从单用户本地部署扩展为支持多用户并发访问的云端服务，核心架构基于微服务模式，使用容器化部署，支持水平扩展。

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                           Client Layer                              │
│  - Web UI (React)                                                   │
│  - Mobile App                                                       │
│  - API Clients (SDK)                                                │
└────────────────────────┬────────────────────────────────────────────┘
                         │ HTTPS/WSS
                         ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        API Gateway Layer                            │
│  - Nginx / Kong                                                     │
│  - TLS Termination                                                  │
│  - Rate Limiting                                                    │
│  - JWT Validation                                                   │
│  - Request Routing                                                  │
└────────────────────────┬────────────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
         ▼               ▼               ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  Auth Service    │  │  Task Service    │  │  Session Service │
│  (FastAPI)       │  │  (FastAPI)       │  │  (FastAPI)       │
│                  │  │                  │  │                  │
│  - Login         │  │  - Submit Task   │  │  - Create        │
│  - Register      │  │  - Query Status  │  │  - List          │
│  - JWT Issue     │  │  - Cancel Task   │  │  - Delete        │
│  - RBAC          │  │  - Get Result    │  │  - Encrypt       │
└────────┬─────────┘  └────────┬─────────┘  └────────┬─────────┘
         │                     │                     │
         └─────────────────────┼─────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        Core Execution Layer                         │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │              Task Queue (Redis + Celery)                     │  │
│  │  - Priority Queue                                            │  │
│  │  - Task Scheduling                                           │  │
│  │  - Retry Logic                                               │  │
│  │  - Dead Letter Queue                                         │  │
│  └────────────────────────┬─────────────────────────────────────┘  │
│                           │                                         │
│                           ▼                                         │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │           Task Executor Workers (Celery Workers)             │  │
│  │                                                              │  │
│  │  Worker 1    Worker 2    Worker 3    ...    Worker N        │  │
│  │     │            │            │                 │            │  │
│  │     └────────────┴────────────┴─────────────────┘            │  │
│  │                           │                                   │  │
│  │                           ▼                                   │  │
│  │              ┌─────────────────────────┐                     │  │
│  │              │  DeepSeek Brain (AI)    │                     │  │
│  │              │  - Task Planning        │                     │  │
│  │              │  - Result Evaluation    │                     │  │
│  │              │  - Correction Decision  │                     │  │
│  │              └────────┬────────────────┘                     │  │
│  │                       │                                       │  │
│  │                       ▼                                       │  │
│  │              ┌─────────────────────────┐                     │  │
│  │              │  Resource Pool Manager  │                     │  │
│  │              │  - Allocate Instance    │                     │  │
│  │              │  - Health Check         │                     │  │
│  │              │  - Auto Scaling         │                     │  │
│  │              └────────┬────────────────┘                     │  │
│  │                       │                                       │  │
│  └───────────────────────┼───────────────────────────────────────┘  │
└───────────────────────────┼───────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    Browser Instance Layer                           │
│                                                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │ PinchTab     │  │ PinchTab     │  │ PinchTab     │             │
│  │ Instance 1   │  │ Instance 2   │  │ Instance N   │             │
│  │              │  │              │  │              │             │
│  │ User A       │  │ User B       │  │ User N       │             │
│  │ Session      │  │ Session      │  │ Session      │             │
│  └──────────────┘  └──────────────┘  └──────────────┘             │
└─────────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      Data Persistence Layer                         │
│                                                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │ PostgreSQL   │  │ Redis        │  │ Object       │             │
│  │              │  │              │  │ Storage      │             │
│  │ - Users      │  │ - Cache      │  │ (MinIO/S3)   │             │
│  │ - Sessions   │  │ - Queue      │  │              │             │
│  │ - Tasks      │  │ - Locks      │  │ - Logs       │             │
│  │ - Logs       │  │ - PubSub     │  │ - Results    │             │
│  └──────────────┘  └──────────────┘  └──────────────┘             │
└─────────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    Monitoring & Logging Layer                       │
│                                                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │ Prometheus   │  │ Grafana      │  │ ELK Stack    │             │
│  │ (Metrics)    │  │ (Dashboard)  │  │ (Logs)       │             │
│  └──────────────┘  └──────────────┘  └──────────────┘             │
└─────────────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

```
User Request Flow:
1. Client → API Gateway (TLS, Auth)
2. API Gateway → Auth Service (JWT Validation)
3. API Gateway → Task Service (Submit Task)
4. Task Service → PostgreSQL (Save Task)
5. Task Service → Redis Queue (Enqueue Task)
6. Celery Worker → Redis Queue (Dequeue Task)
7. Task Executor → Resource Pool (Allocate Browser)
8. Task Executor → DeepSeek Brain (Plan)
9. Task Executor → PinchTab Instance (Execute)
10. Task Executor → PostgreSQL (Update Status)
11. Task Executor → WebSocket (Push Progress)
12. Client ← WebSocket (Receive Updates)
```

## Database Schema

### Users Table

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user', -- 'user' or 'admin'
    api_key VARCHAR(64) UNIQUE,
    rate_limit_tier VARCHAR(20) DEFAULT 'standard',
    max_concurrent_tasks INTEGER DEFAULT 5,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_api_key (api_key)
);
```

### Sessions Table

```sql
CREATE TABLE sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    platform VARCHAR(50) NOT NULL, -- 'douyin', 'youtube', etc.
    session_name VARCHAR(100),
    cookies_encrypted TEXT NOT NULL, -- Encrypted JSON
    encryption_key_id VARCHAR(64) NOT NULL,
    url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    last_used_at TIMESTAMP,
    is_valid BOOLEAN DEFAULT TRUE,
    INDEX idx_user_platform (user_id, platform),
    INDEX idx_expires_at (expires_at)
);
```

### Tasks Table

```sql
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    task_type VARCHAR(50) NOT NULL, -- 'publish_video', 'boost_video', etc.
    priority INTEGER DEFAULT 5, -- 1-10, higher = more priority
    status VARCHAR(20) NOT NULL DEFAULT 'pending', 
    -- Status: pending, queued, running, completed, failed, cancelled
    parameters JSONB NOT NULL,
    result JSONB,
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    max_retries INTEGER DEFAULT 3,
    browser_instance_id VARCHAR(100),
    session_id UUID REFERENCES sessions(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    queued_at TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_status (user_id, status),
    INDEX idx_status_priority (status, priority DESC),
    INDEX idx_created_at (created_at DESC)
);
```

### Task Execution Logs Table

```sql
CREATE TABLE task_execution_logs (
    id BIGSERIAL PRIMARY KEY,
    task_id UUID NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    step_number INTEGER NOT NULL,
    action VARCHAR(50) NOT NULL,
    action_params JSONB,
    result JSONB,
    status VARCHAR(20) NOT NULL,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_task_id (task_id),
    INDEX idx_created_at (created_at DESC)
);
```

### Audit Logs Table

```sql
CREATE TABLE audit_logs (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(50),
    resource_id VARCHAR(100),
    ip_address INET,
    user_agent TEXT,
    details JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_action (action),
    INDEX idx_created_at (created_at DESC)
);
```

## API Design

### Authentication Endpoints

#### POST /api/v1/auth/register
```json
Request:
{
  "username": "user123",
  "email": "user@example.com",
  "password": "SecurePass123!"
}

Response (201):
{
  "id": "uuid",
  "username": "user123",
  "email": "user@example.com",
  "role": "user",
  "created_at": "2026-03-18T10:00:00Z"
}
```

#### POST /api/v1/auth/login
```json
Request:
{
  "username": "user123",
  "password": "SecurePass123!"
}

Response (200):
{
  "access_token": "eyJhbGc...",
  "token_type": "Bearer",
  "expires_in": 3600,
  "user": {
    "id": "uuid",
    "username": "user123",
    "role": "user"
  }
}
```

#### POST /api/v1/auth/refresh
```json
Request:
{
  "refresh_token": "eyJhbGc..."
}

Response (200):
{
  "access_token": "eyJhbGc...",
  "expires_in": 3600
}
```

### Task Endpoints

#### POST /api/v1/tasks
```json
Request:
{
  "task_type": "publish_video",
  "parameters": {
    "platform": "douyin",
    "video_path": "/path/to/video.mp4",
    "title": "My Video",
    "description": "Description",
    "tags": ["tag1", "tag2"]
  },
  "session_id": "uuid",
  "priority": 5
}

Response (201):
{
  "id": "uuid",
  "status": "pending",
  "created_at": "2026-03-18T10:00:00Z",
  "estimated_start_time": "2026-03-18T10:05:00Z"
}
```

#### GET /api/v1/tasks/{task_id}
```json
Response (200):
{
  "id": "uuid",
  "task_type": "publish_video",
  "status": "running",
  "progress": 45,
  "created_at": "2026-03-18T10:00:00Z",
  "started_at": "2026-03-18T10:05:00Z",
  "current_step": "Uploading video",
  "result": null
}
```

#### GET /api/v1/tasks
```json
Query Parameters:
- status: pending|queued|running|completed|failed
- page: 1
- page_size: 20

Response (200):
{
  "tasks": [...],
  "total": 100,
  "page": 1,
  "page_size": 20,
  "total_pages": 5
}
```

#### DELETE /api/v1/tasks/{task_id}
```json
Response (200):
{
  "id": "uuid",
  "status": "cancelled",
  "message": "Task cancelled successfully"
}
```

### Session Endpoints

#### POST /api/v1/sessions
```json
Request:
{
  "platform": "douyin",
  "session_name": "My Douyin Account"
}

Response (201):
{
  "id": "uuid",
  "platform": "douyin",
  "session_name": "My Douyin Account",
  "login_url": "wss://api.example.com/sessions/uuid/login",
  "status": "awaiting_login"
}
```

#### GET /api/v1/sessions
```json
Response (200):
{
  "sessions": [
    {
      "id": "uuid",
      "platform": "douyin",
      "session_name": "My Douyin Account",
      "is_valid": true,
      "last_used_at": "2026-03-18T09:00:00Z",
      "expires_at": "2026-03-25T10:00:00Z"
    }
  ]
}
```

#### DELETE /api/v1/sessions/{session_id}
```json
Response (200):
{
  "message": "Session deleted successfully"
}
```

### WebSocket Endpoint

#### WS /api/v1/tasks/{task_id}/stream
```json
Client → Server:
{
  "action": "subscribe",
  "token": "jwt_token"
}

Server → Client (Progress Updates):
{
  "type": "progress",
  "task_id": "uuid",
  "status": "running",
  "progress": 45,
  "current_step": "Uploading video",
  "timestamp": "2026-03-18T10:05:30Z"
}

Server → Client (Completion):
{
  "type": "completed",
  "task_id": "uuid",
  "status": "completed",
  "result": {...},
  "timestamp": "2026-03-18T10:10:00Z"
}
```

## Component Design

### 1. Auth Service

**Technology**: FastAPI + PyJWT + Passlib

**Responsibilities**:
- User registration and login
- JWT token generation and validation
- Password hashing (bcrypt)
- Role-based access control
- API key management

**Key Classes**:

```python
class AuthService:
    def register_user(username, email, password) -> User
    def authenticate_user(username, password) -> Optional[User]
    def create_access_token(user_id, role) -> str
    def verify_token(token) -> Optional[Dict]
    def hash_password(password) -> str
    def verify_password(plain_password, hashed_password) -> bool
    def generate_api_key(user_id) -> str

class RBACManager:
    def check_permission(user_role, resource, action) -> bool
    def get_user_permissions(user_role) -> List[str]
```

### 2. Task Service

**Technology**: FastAPI + Celery + Redis

**Responsibilities**:
- Task submission and validation
- Task status tracking
- Task cancellation
- Result retrieval
- WebSocket progress streaming

**Key Classes**:

```python
class TaskService:
    def submit_task(user_id, task_type, parameters, priority) -> Task
    def get_task(task_id, user_id) -> Optional[Task]
    def list_tasks(user_id, filters, pagination) -> List[Task]
    def cancel_task(task_id, user_id) -> bool
    def update_task_status(task_id, status, result) -> bool
    
class TaskValidator:
    def validate_task_parameters(task_type, parameters) -> bool
    def check_user_limits(user_id) -> bool
    def estimate_resources(task_type, parameters) -> ResourceEstimate

class WebSocketManager:
    def subscribe(task_id, websocket) -> None
    def unsubscribe(task_id, websocket) -> None
    def broadcast_progress(task_id, progress_data) -> None
```

### 3. Session Service

**Technology**: FastAPI + Cryptography

**Responsibilities**:
- Session creation and management
- Cookie encryption/decryption
- Session validation
- Session cleanup

**Key Classes**:

```python
class SessionService:
    def create_session(user_id, platform, session_name) -> Session
    def get_session(session_id, user_id) -> Optional[Session]
    def list_sessions(user_id, platform) -> List[Session]
    def delete_session(session_id, user_id) -> bool
    def validate_session(session_id) -> bool
    
class SessionEncryption:
    def encrypt_cookies(cookies, user_id) -> Tuple[str, str]
    def decrypt_cookies(encrypted_data, encryption_key_id, user_id) -> List[Dict]
    def rotate_encryption_key(user_id) -> str
```

### 4. Resource Pool Manager

**Technology**: Python + Docker SDK / Kubernetes Client

**Responsibilities**:
- Browser instance lifecycle management
- Resource allocation and deallocation
- Health monitoring
- Auto-scaling
- Per-user resource limits

**Key Classes**:

```python
class ResourcePoolManager:
    def __init__(min_instances, max_instances, scale_threshold)
    
    def allocate_instance(user_id, task_id) -> BrowserInstance
    def deallocate_instance(instance_id) -> bool
    def get_available_instances() -> List[BrowserInstance]
    def check_instance_health(instance_id) -> HealthStatus
    def scale_up(count) -> List[BrowserInstance]
    def scale_down(count) -> bool
    def enforce_user_limits(user_id) -> bool
    
class BrowserInstance:
    def __init__(instance_id, user_id, pinchtab_url)
    def start() -> bool
    def stop() -> bool
    def is_healthy() -> bool
    def get_metrics() -> InstanceMetrics
    def reset() -> bool
```

### 5. Task Executor (Celery Worker)

**Technology**: Celery + DeepSeek API + PinchTab Client

**Responsibilities**:
- Task execution orchestration
- AI-Browser coordination
- Progress reporting
- Error handling and retry
- Result persistence

**Key Classes**:

```python
class TaskExecutorWorker:
    def execute_task(task_id) -> TaskResult
    def _setup_execution(task) -> ExecutionContext
    def _execute_with_feedback_loop(context) -> TaskResult
    def _cleanup_execution(context) -> None
    def _handle_error(task, error) -> None
    
class ExecutionContext:
    task: Task
    user: User
    session: Session
    browser_instance: BrowserInstance
    deepseek_brain: DeepSeekBrain
    progress_reporter: ProgressReporter
    
class ProgressReporter:
    def report_progress(task_id, progress, message) -> None
    def report_step(task_id, step_number, action, result) -> None
    def report_completion(task_id, result) -> None
    def report_failure(task_id, error) -> None
```

### 6. API Gateway

**Technology**: Nginx / Kong

**Responsibilities**:
- TLS termination
- Request routing
- Rate limiting
- JWT validation
- CORS handling
- Request/response logging

**Configuration**:

```nginx
# Rate Limiting
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=100r/m;

# JWT Validation
location /api/ {
    auth_request /auth/validate;
    proxy_pass http://backend;
}

# WebSocket Support
location /api/v1/tasks/ {
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
}
```

## Deployment Architecture

### Container Architecture

```yaml
# docker-compose.yml
version: '3.8'

services:
  # API Gateway
  nginx:
    image: nginx:alpine
    ports:
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - auth-service
      - task-service
      - session-service
  
  # Auth Service
  auth-service:
    build: ./services/auth
    environment:
      - DATABASE_URL=postgresql://...
      - JWT_SECRET=...
    depends_on:
      - postgres
      - redis
  
  # Task Service
  task-service:
    build: ./services/task
    environment:
      - DATABASE_URL=postgresql://...
      - REDIS_URL=redis://...
    depends_on:
      - postgres
      - redis
  
  # Session Service
  session-service:
    build: ./services/session
    environment:
      - DATABASE_URL=postgresql://...
      - ENCRYPTION_KEY=...
    depends_on:
      - postgres
  
  # Celery Workers
  celery-worker:
    build: ./services/worker
    command: celery -A tasks worker --loglevel=info
    environment:
      - DATABASE_URL=postgresql://...
      - REDIS_URL=redis://...
      - DEEPSEEK_API_KEY=...
    depends_on:
      - redis
      - postgres
    deploy:
      replicas: 3
  
  # Resource Pool Manager
  resource-manager:
    build: ./services/resource-manager
    environment:
      - DOCKER_HOST=unix:///var/run/docker.sock
      - MIN_INSTANCES=2
      - MAX_INSTANCES=20
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
  
  # PostgreSQL
  postgres:
    image: postgres:15
    environment:
      - POSTGRES_DB=pinchtab
      - POSTGRES_USER=pinchtab
      - POSTGRES_PASSWORD=...
    volumes:
      - postgres-data:/var/lib/postgresql/data
  
  # Redis
  redis:
    image: redis:7-alpine
    volumes:
      - redis-data:/data
  
  # Monitoring
  prometheus:
    image: prom/prometheus
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus-data:/prometheus
  
  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    volumes:
      - grafana-data:/var/lib/grafana

volumes:
  postgres-data:
  redis-data:
  prometheus-data:
  grafana-data:
```

### Kubernetes Deployment (Production)

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: task-service
spec:
  replicas: 3
  selector:
    matchLabels:
      app: task-service
  template:
    metadata:
      labels:
        app: task-service
    spec:
      containers:
      - name: task-service
        image: pinchtab/task-service:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: task-service
spec:
  selector:
    app: task-service
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: ClusterIP
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: task-service-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: task-service
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

## Security Design

### Authentication Flow

```
1. User Login:
   Client → POST /api/v1/auth/login {username, password}
   Server → Verify credentials (bcrypt)
   Server → Generate JWT (HS256, 1h expiry)
   Server → Return {access_token, refresh_token}

2. API Request:
   Client → GET /api/v1/tasks (Authorization: Bearer <token>)
   API Gateway → Verify JWT signature
   API Gateway → Check token expiry
   API Gateway → Extract user_id and role
   API Gateway → Forward to backend with X-User-ID header
   Backend → Process request with user context

3. Token Refresh:
   Client → POST /api/v1/auth/refresh {refresh_token}
   Server → Verify refresh token
   Server → Generate new access token
   Server → Return {access_token}
```

### Session Encryption

```python
# Encryption Strategy: AES-256-GCM with per-user keys

def encrypt_session_cookies(cookies: List[Dict], user_id: str) -> Tuple[str, str]:
    # 1. Generate or retrieve user's encryption key
    encryption_key = get_or_create_user_key(user_id)
    
    # 2. Serialize cookies to JSON
    cookies_json = json.dumps(cookies)
    
    # 3. Encrypt with AES-256-GCM
    cipher = AES.new(encryption_key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(cookies_json.encode())
    
    # 4. Combine nonce + tag + ciphertext
    encrypted_data = base64.b64encode(
        cipher.nonce + tag + ciphertext
    ).decode()
    
    # 5. Return encrypted data and key ID
    return encrypted_data, get_key_id(user_id)

def decrypt_session_cookies(encrypted_data: str, key_id: str, user_id: str) -> List[Dict]:
    # 1. Retrieve encryption key
    encryption_key = get_user_key(key_id, user_id)
    
    # 2. Decode base64
    data = base64.b64decode(encrypted_data)
    
    # 3. Extract nonce, tag, ciphertext
    nonce = data[:16]
    tag = data[16:32]
    ciphertext = data[32:]
    
    # 4. Decrypt
    cipher = AES.new(encryption_key, AES.MODE_GCM, nonce=nonce)
    plaintext = cipher.decrypt_and_verify(ciphertext, tag)
    
    # 5. Parse JSON
    return json.loads(plaintext.decode())
```

### Rate Limiting Strategy

```python
# Redis-based sliding window rate limiter

class RateLimiter:
    def __init__(self, redis_client):
        self.redis = redis_client
    
    def check_rate_limit(self, user_id: str, limit: int, window: int) -> bool:
        """
        Args:
            user_id: User identifier
            limit: Maximum requests allowed
            window: Time window in seconds
        
        Returns:
            True if request is allowed, False if rate limit exceeded
        """
        key = f"rate_limit:{user_id}"
        now = time.time()
        
        # Remove old entries outside the window
        self.redis.zremrangebyscore(key, 0, now - window)
        
        # Count requests in current window
        current_count = self.redis.zcard(key)
        
        if current_count >= limit:
            return False
        
        # Add current request
        self.redis.zadd(key, {str(now): now})
        self.redis.expire(key, window)
        
        return True
```

## Monitoring and Observability

### Metrics to Track

```python
# Prometheus Metrics

# Request Metrics
http_requests_total = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
http_request_duration_seconds = Histogram('http_request_duration_seconds', 'HTTP request duration')

# Task Metrics
tasks_submitted_total = Counter('tasks_submitted_total', 'Total tasks submitted', ['task_type'])
tasks_completed_total = Counter('tasks_completed_total', 'Total tasks completed', ['task_type', 'status'])
task_execution_duration_seconds = Histogram('task_execution_duration_seconds', 'Task execution duration', ['task_type'])
tasks_in_queue = Gauge('tasks_in_queue', 'Number of tasks in queue')
tasks_running = Gauge('tasks_running', 'Number of running tasks')

# Resource Metrics
browser_instances_total = Gauge('browser_instances_total', 'Total browser instances')
browser_instances_available = Gauge('browser_instances_available', 'Available browser instances')
browser_instance_cpu_usage = Gauge('browser_instance_cpu_usage', 'CPU usage per instance', ['instance_id'])
browser_instance_memory_usage = Gauge('browser_instance_memory_usage', 'Memory usage per instance', ['instance_id'])

# User Metrics
active_users = Gauge('active_users', 'Number of active users')
user_concurrent_tasks = Gauge('user_concurrent_tasks', 'Concurrent tasks per user', ['user_id'])
```

### Logging Strategy

```python
# Structured JSON Logging

import structlog

logger = structlog.get_logger()

# Request Logging
logger.info(
    "api_request",
    method="POST",
    endpoint="/api/v1/tasks",
    user_id="uuid",
    ip_address="1.2.3.4",
    duration_ms=150,
    status_code=201
)

# Task Logging
logger.info(
    "task_submitted",
    task_id="uuid",
    user_id="uuid",
    task_type="publish_video",
    priority=5
)

logger.info(
    "task_step",
    task_id="uuid",
    step_number=3,
    action="click",
    status="success"
)

# Error Logging
logger.error(
    "task_failed",
    task_id="uuid",
    error_type="BrowserError",
    error_message="Element not found",
    stack_trace="..."
)
```

## Scalability Considerations

### Horizontal Scaling

1. **API Services**: Stateless, can scale horizontally behind load balancer
2. **Celery Workers**: Add more workers to handle increased task load
3. **Browser Instances**: Dynamic scaling based on demand
4. **Database**: Read replicas for query scaling, sharding for write scaling

### Resource Optimization

```python
# Browser Instance Pooling Strategy

class InstancePool:
    def __init__(self):
        self.warm_pool_size = 5  # Pre-warmed instances
        self.max_idle_time = 600  # 10 minutes
        self.scale_up_threshold = 0.8  # 80% utilization
        self.scale_down_threshold = 0.3  # 30% utilization
    
    def maintain_warm_pool(self):
        """Keep a pool of pre-warmed instances ready"""
        available = self.get_available_count()
        if available < self.warm_pool_size:
            needed = self.warm_pool_size - available
            self.create_instances(needed)
    
    def auto_scale(self):
        """Auto-scale based on utilization"""
        utilization = self.get_utilization()
        
        if utilization > self.scale_up_threshold:
            self.scale_up()
        elif utilization < self.scale_down_threshold:
            self.scale_down()
    
    def reclaim_idle_instances(self):
        """Reclaim instances idle for too long"""
        idle_instances = self.get_idle_instances(self.max_idle_time)
        for instance in idle_instances:
            self.terminate_instance(instance.id)
```

## Migration Strategy

### Phase 1: Infrastructure Setup
- Set up Kubernetes cluster or Docker Swarm
- Deploy PostgreSQL and Redis
- Configure monitoring (Prometheus + Grafana)

### Phase 2: Core Services
- Deploy Auth Service
- Deploy Task Service
- Deploy Session Service
- Set up API Gateway

### Phase 3: Execution Layer
- Deploy Resource Pool Manager
- Deploy Celery Workers
- Integrate with existing DeepSeek Brain and PinchTab Client

### Phase 4: Testing and Optimization
- Load testing
- Performance tuning
- Security audit

### Phase 5: Production Rollout
- Gradual traffic migration
- Monitor metrics
- Iterate based on feedback

## Open Questions and Future Enhancements

1. **Browser Instance Isolation**: Consider using separate VMs or stronger isolation for security
2. **Cost Optimization**: Implement spot instances or preemptible VMs for cost savings
3. **Multi-Region Deployment**: Deploy across multiple regions for lower latency
4. **Advanced Scheduling**: Implement more sophisticated task scheduling algorithms
5. **User Quotas**: Add billing integration and usage-based quotas
6. **API Versioning**: Plan for API evolution and backward compatibility
7. **Disaster Recovery**: Implement backup and disaster recovery procedures
