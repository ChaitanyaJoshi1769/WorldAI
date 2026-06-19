# Phase 2 Implementation - Storage, Users, Organizations & Frontend

**Status**: In Progress  
**Target Duration**: Weeks 3-4  
**Date Started**: 2026-06-19

## Overview

Phase 2 expands on Phase 1 foundation by implementing:
- Users Service (user profiles, settings, preferences)
- Organizations Service (team management, billing)
- Frontend (Next.js with authentication UI)
- Kubernetes manifests for new services

## Implementation Details

### 1. Users Service (Python/FastAPI)

**Location**: `services/users/`

#### Key Features
- User profile management (bio, avatar, social links)
- User preferences and settings
- Notification preferences
- Activity session tracking
- User status and verification

#### Database Models
- `UserProfile` - Extended profile information
- `UserNotificationPreferences` - Notification settings
- `UserSession` - Activity tracking

#### Endpoints (Planned)
```
GET    /api/v1/users/me              # Current user profile
GET    /api/v1/users/{id}            # Get user profile
PATCH  /api/v1/users/{id}            # Update profile
GET    /api/v1/users/{id}/preferences # Get preferences
PATCH  /api/v1/users/{id}/preferences # Update preferences
POST   /api/v1/users/{id}/avatar     # Upload avatar
GET    /api/v1/users/{id}/sessions   # Get user sessions
```

### 2. Organizations Service (Python/FastAPI)

**Location**: `services/organizations/`

#### Key Features
- Organization management
- Team and member management
- Permissions and roles
- Billing and subscriptions
- Audit logging

#### Database Models (Planned)
- `Organization` - Organization details
- `Team` - Team information
- `TeamMember` - Team membership
- `Permission` - Fine-grained permissions
- `BillingPlan` - Subscription plans

#### Endpoints (Planned)
```
GET    /api/v1/organizations         # List orgs
POST   /api/v1/organizations         # Create org
GET    /api/v1/organizations/{id}    # Get org
PATCH  /api/v1/organizations/{id}    # Update org
GET    /api/v1/organizations/{id}/members   # Get members
POST   /api/v1/organizations/{id}/members   # Add member
DELETE /api/v1/organizations/{id}/members/{user_id} # Remove member
```

### 3. Frontend (Next.js)

**Location**: `apps/web/`

#### Architecture
- Next.js 15 with App Router
- TypeScript strict mode
- TanStack Query for data fetching
- Zustand for state management
- Tailwind CSS for styling

#### Pages Implemented
- `/` - Landing page
- `/auth/login` - Login page
- `/auth/register` - Registration page
- `/dashboard` - Main dashboard

#### Pages Planned
- `/dashboard/worlds` - Worlds list
- `/dashboard/datasets` - Datasets list
- `/dashboard/training` - Training jobs
- `/dashboard/settings` - User settings
- `/organizations/[id]` - Organization dashboard

### 4. Kubernetes Manifests

**Location**: `infrastructure/kubernetes/base/`

New manifests:
- `users-deployment.yaml` - Users service deployment
- `organizations-deployment.yaml` - Organizations service deployment

### 5. API Gateway Updates

Updated to route to new services:
- `/api/v1/users/*` → users service (8002)
- `/api/v1/organizations/*` → organizations service (8003)

## Development Workflow

### Local Development

```bash
# Start all services
docker-compose -f docker-compose.dev.yml up -d

# Start frontend dev server
cd apps/web
npm install
npm run dev

# Access at http://localhost:3000
```

### API Testing

```bash
# Register user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","username":"testuser",
       "password":"SecurePass123!","first_name":"Test"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"SecurePass123!"}'

# Get user profile (with token)
curl -H "Authorization: Bearer <token>" \
  http://localhost:8000/api/v1/users/me
```

## Database Migrations

New migrations for Phase 2:

```sql
-- Users service
CREATE TABLE user_profiles (
  id UUID PRIMARY KEY,
  user_id UUID UNIQUE NOT NULL,
  bio TEXT,
  avatar_url TEXT,
  location VARCHAR(255),
  website VARCHAR(255),
  github_username VARCHAR(255),
  twitter_username VARCHAR(255),
  linkedin_profile VARCHAR(255),
  preferences JSONB DEFAULT '{}',
  settings JSONB DEFAULT '{}',
  is_public BOOLEAN DEFAULT FALSE,
  is_verified BOOLEAN DEFAULT FALSE,
  verified_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW(),
  deleted_at TIMESTAMP
);

-- Organizations service
CREATE TABLE organization_teams (
  id UUID PRIMARY KEY,
  organization_id UUID NOT NULL REFERENCES organizations(id),
  name VARCHAR(255) NOT NULL,
  description TEXT,
  created_by UUID NOT NULL REFERENCES users(id),
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE team_members (
  id UUID PRIMARY KEY,
  team_id UUID NOT NULL REFERENCES organization_teams(id),
  user_id UUID NOT NULL REFERENCES users(id),
  role VARCHAR(50) DEFAULT 'member',
  joined_at TIMESTAMP DEFAULT NOW(),
  UNIQUE(team_id, user_id)
);
```

## API Specifications

### Users Service API

#### GET /users/me
Returns authenticated user profile

**Response** (200):
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "username": "username",
  "first_name": "John",
  "last_name": "Doe",
  "profile": {
    "bio": "AI researcher",
    "avatar_url": "https://...",
    "location": "San Francisco, CA",
    "github_username": "johndoe"
  },
  "created_at": "2026-06-19T10:00:00Z",
  "updated_at": "2026-06-19T10:00:00Z"
}
```

### Organizations Service API

#### GET /organizations
Lists all organizations for current user

**Response** (200):
```json
{
  "data": [
    {
      "id": "uuid",
      "name": "Acme Corp",
      "slug": "acme-corp",
      "subscription_tier": "pro",
      "member_count": 5,
      "created_at": "2026-06-19T10:00:00Z"
    }
  ],
  "pagination": {
    "total": 1,
    "page": 1,
    "per_page": 20
  }
}
```

#### POST /organizations
Create new organization

**Request**:
```json
{
  "name": "Acme Corp",
  "slug": "acme-corp",
  "description": "AI research company"
}
```

**Response** (201):
```json
{
  "id": "uuid",
  "name": "Acme Corp",
  "slug": "acme-corp",
  "description": "AI research company",
  "owner_id": "uuid",
  "created_at": "2026-06-19T10:00:00Z"
}
```

## Testing Strategy

### Unit Tests
- User profile management
- Organization operations
- Permission checks
- API endpoint validation

### Integration Tests
- Auth → Users flow
- Users → Organizations flow
- Frontend → Backend integration

### E2E Tests
- Complete registration flow
- Login → Dashboard
- Organization creation
- Team management

## Performance Targets

| Metric | Target |
|--------|--------|
| User Profile Load | < 100ms |
| Organization List | < 200ms |
| Avatar Upload | < 2s |
| Page Load | < 1s |
| API Response | < 500ms |

## Security Considerations

✅ JWT validation for all endpoints
✅ Rate limiting on registration
✅ Email verification for new accounts
✅ CORS configured properly
✅ Audit logging for org changes
✅ Permission checks on all operations

## Deployment

### Docker Compose
```bash
docker-compose -f docker-compose.dev.yml up -d
```

### Kubernetes
```bash
# Create secrets
kubectl create secret generic users-secret \
  --from-literal=database-url='...' -n atlas
kubectl create secret generic organizations-secret \
  --from-literal=database-url='...' -n atlas

# Deploy
kubectl apply -f infrastructure/kubernetes/base/users-deployment.yaml
kubectl apply -f infrastructure/kubernetes/base/organizations-deployment.yaml

# Verify
kubectl get deployments -n atlas
kubectl get services -n atlas
```

## Next Steps (Phase 3)

- [ ] Dataset management service
- [ ] Asset storage service
- [ ] Embeddings service
- [ ] Data pipelines
- [ ] Synthetic data generation

## Status Checklist

- [x] Users Service scaffolding
- [x] Organizations Service scaffolding
- [x] Frontend scaffolding (Next.js)
- [x] Kubernetes manifests
- [ ] Database migrations
- [ ] API endpoint implementations
- [ ] Frontend pages
- [ ] Integration tests
- [ ] Deployment testing
- [ ] Documentation

---

**Phase 2 Target**: Complete by end of Week 4
**Phase 3**: Begin Week 5 (Dataset & World Model Services)
