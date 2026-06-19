# Atlas Worlds - Database Schema

## Overview

PostgreSQL as primary database with the following design principles:

- ACID compliance for data consistency
- Proper indexing for performance
- Audit trails for compliance
- Soft deletes where appropriate
- UUID primary keys for distributed systems
- Timestamped records

## Core Tables

### users
```sql
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email VARCHAR(255) UNIQUE NOT NULL,
  username VARCHAR(255) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  first_name VARCHAR(255),
  last_name VARCHAR(255),
  avatar_url TEXT,
  bio TEXT,
  organization_id UUID REFERENCES organizations(id) ON DELETE SET NULL,
  role VARCHAR(50) NOT NULL DEFAULT 'member', -- admin, member, viewer
  status VARCHAR(50) NOT NULL DEFAULT 'active', -- active, suspended, deleted
  email_verified BOOLEAN DEFAULT FALSE,
  verified_at TIMESTAMP,
  last_login_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_organization_id ON users(organization_id);
CREATE INDEX idx_users_username ON users(username);
```

### organizations
```sql
CREATE TABLE organizations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) NOT NULL,
  slug VARCHAR(255) UNIQUE NOT NULL,
  description TEXT,
  logo_url TEXT,
  website TEXT,
  owner_id UUID NOT NULL REFERENCES users(id),
  subscription_tier VARCHAR(50) NOT NULL DEFAULT 'free', -- free, pro, enterprise
  subscription_status VARCHAR(50) NOT NULL DEFAULT 'active', -- active, past_due, canceled
  stripe_customer_id VARCHAR(255),
  stripe_subscription_id VARCHAR(255),
  billing_email VARCHAR(255),
  billing_address JSONB,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP
);

CREATE INDEX idx_organizations_slug ON organizations(slug);
CREATE INDEX idx_organizations_owner_id ON organizations(owner_id);
```

### organization_members
```sql
CREATE TABLE organization_members (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role VARCHAR(50) NOT NULL DEFAULT 'member', -- owner, admin, member, viewer
  joined_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  invited_by UUID REFERENCES users(id),
  invited_at TIMESTAMP,
  accepted_at TIMESTAMP,
  
  UNIQUE(organization_id, user_id)
);

CREATE INDEX idx_organization_members_org_id ON organization_members(organization_id);
CREATE INDEX idx_organization_members_user_id ON organization_members(user_id);
```

### sessions
```sql
CREATE TABLE sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  token_hash VARCHAR(255) NOT NULL,
  device_info JSONB,
  ip_address VARCHAR(45),
  expires_at TIMESTAMP NOT NULL,
  revoked_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  
  CHECK (expires_at > created_at)
);

CREATE INDEX idx_sessions_user_id ON sessions(user_id);
CREATE INDEX idx_sessions_expires_at ON sessions(expires_at);
```

### api_keys
```sql
CREATE TABLE api_keys (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
  name VARCHAR(255) NOT NULL,
  key_hash VARCHAR(255) NOT NULL UNIQUE,
  key_preview VARCHAR(20) NOT NULL, -- first 8 chars, for display
  permissions TEXT[] DEFAULT '{}',
  last_used_at TIMESTAMP,
  expires_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  revoked_at TIMESTAMP
);

CREATE INDEX idx_api_keys_user_id ON api_keys(user_id);
CREATE INDEX idx_api_keys_organization_id ON api_keys(organization_id);
CREATE INDEX idx_api_keys_key_hash ON api_keys(key_hash);
```

---

## World Model Tables

### worlds
```sql
CREATE TABLE worlds (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES organizations(id),
  name VARCHAR(255) NOT NULL,
  slug VARCHAR(255),
  description TEXT,
  thumbnail_url TEXT,
  parent_world_id UUID REFERENCES worlds(id), -- for forked worlds
  visibility VARCHAR(50) NOT NULL DEFAULT 'private', -- private, internal, public
  created_by UUID NOT NULL REFERENCES users(id),
  version INT NOT NULL DEFAULT 1,
  state JSONB, -- Current state snapshot
  metadata JSONB DEFAULT '{}',
  size_bytes BIGINT DEFAULT 0,
  view_count INT DEFAULT 0,
  fork_count INT DEFAULT 0,
  star_count INT DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  published_at TIMESTAMP,
  deleted_at TIMESTAMP,
  
  UNIQUE(organization_id, slug)
);

CREATE INDEX idx_worlds_organization_id ON worlds(organization_id);
CREATE INDEX idx_worlds_created_by ON worlds(created_by);
CREATE INDEX idx_worlds_parent_world_id ON worlds(parent_world_id);
CREATE INDEX idx_worlds_visibility ON worlds(visibility);
```

### scenes
```sql
CREATE TABLE scenes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  world_id UUID NOT NULL REFERENCES worlds(id) ON DELETE CASCADE,
  name VARCHAR(255) NOT NULL,
  description TEXT,
  scene_data JSONB NOT NULL, -- Scene graph, entities, components
  environment JSONB DEFAULT '{}', -- Lighting, weather, physics settings
  version INT NOT NULL DEFAULT 1,
  created_by UUID NOT NULL REFERENCES users(id),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_scenes_world_id ON scenes(world_id);
```

### world_snapshots
```sql
CREATE TABLE world_snapshots (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  world_id UUID NOT NULL REFERENCES worlds(id) ON DELETE CASCADE,
  version INT NOT NULL,
  snapshot_data JSONB NOT NULL,
  size_bytes BIGINT,
  created_by UUID NOT NULL REFERENCES users(id),
  message TEXT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE(world_id, version)
);

CREATE INDEX idx_world_snapshots_world_id ON world_snapshots(world_id);
CREATE INDEX idx_world_snapshots_created_at ON world_snapshots(created_at);
```

---

## Dataset Tables

### datasets
```sql
CREATE TABLE datasets (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES organizations(id),
  name VARCHAR(255) NOT NULL,
  description TEXT,
  dataset_type VARCHAR(50) NOT NULL, -- image, video, point_cloud, mesh, mixed
  source_type VARCHAR(50) NOT NULL, -- upload, api, simulation, benchmark
  storage_path TEXT NOT NULL,
  size_bytes BIGINT DEFAULT 0,
  record_count INT DEFAULT 0,
  version INT NOT NULL DEFAULT 1,
  visibility VARCHAR(50) NOT NULL DEFAULT 'private',
  created_by UUID NOT NULL REFERENCES users(id),
  metadata JSONB DEFAULT '{}',
  statistics JSONB DEFAULT '{}',
  quality_score FLOAT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_datasets_organization_id ON datasets(organization_id);
CREATE INDEX idx_datasets_created_by ON datasets(created_by);
CREATE INDEX idx_datasets_dataset_type ON datasets(dataset_type);
```

### dataset_records
```sql
CREATE TABLE dataset_records (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  dataset_id UUID NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
  sequence_number INT NOT NULL,
  file_path TEXT NOT NULL,
  file_size BIGINT,
  file_hash VARCHAR(64), -- SHA256
  metadata JSONB DEFAULT '{}',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE(dataset_id, sequence_number)
);

CREATE INDEX idx_dataset_records_dataset_id ON dataset_records(dataset_id);
```

### dataset_splits
```sql
CREATE TABLE dataset_splits (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  dataset_id UUID NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
  split_type VARCHAR(50) NOT NULL, -- train, validation, test
  record_ids UUID[] NOT NULL,
  record_count INT NOT NULL,
  created_by UUID NOT NULL REFERENCES users(id),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE(dataset_id, split_type)
);

CREATE INDEX idx_dataset_splits_dataset_id ON dataset_splits(dataset_id);
```

---

## Model Tables

### models
```sql
CREATE TABLE models (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES organizations(id),
  name VARCHAR(255) NOT NULL,
  slug VARCHAR(255),
  description TEXT,
  model_type VARCHAR(50) NOT NULL, -- dreamer, genie, jepa, custom
  architecture JSONB NOT NULL,
  input_spec JSONB NOT NULL,
  output_spec JSONB NOT NULL,
  parameters INT, -- total parameter count
  version INT NOT NULL DEFAULT 1,
  visibility VARCHAR(50) NOT NULL DEFAULT 'private',
  created_by UUID NOT NULL REFERENCES users(id),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE(organization_id, slug)
);

CREATE INDEX idx_models_organization_id ON models(organization_id);
CREATE INDEX idx_models_model_type ON models(model_type);
```

### model_checkpoints
```sql
CREATE TABLE model_checkpoints (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  model_id UUID NOT NULL REFERENCES models(id) ON DELETE CASCADE,
  checkpoint_number INT NOT NULL,
  checkpoint_path TEXT NOT NULL,
  checkpoint_size BIGINT,
  checkpoint_hash VARCHAR(64),
  metrics JSONB DEFAULT '{}',
  created_by UUID NOT NULL REFERENCES users(id),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE(model_id, checkpoint_number)
);

CREATE INDEX idx_model_checkpoints_model_id ON model_checkpoints(model_id);
```

### model_versions
```sql
CREATE TABLE model_versions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  model_id UUID NOT NULL REFERENCES models(id) ON DELETE CASCADE,
  version_number INT NOT NULL,
  checkpoint_id UUID REFERENCES model_checkpoints(id),
  release_notes TEXT,
  released_by UUID REFERENCES users(id),
  released_at TIMESTAMP,
  downloads INT DEFAULT 0,
  rating FLOAT,
  review_count INT DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE(model_id, version_number)
);

CREATE INDEX idx_model_versions_model_id ON model_versions(model_id);
```

---

## Training Tables

### training_jobs
```sql
CREATE TABLE training_jobs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES organizations(id),
  model_id UUID NOT NULL REFERENCES models(id),
  dataset_id UUID NOT NULL REFERENCES datasets(id),
  name VARCHAR(255) NOT NULL,
  status VARCHAR(50) NOT NULL DEFAULT 'pending', -- pending, starting, running, completed, failed, canceled
  config JSONB NOT NULL,
  hyperparameters JSONB NOT NULL,
  metrics JSONB DEFAULT '{}',
  artifacts JSONB DEFAULT '{}',
  error_message TEXT,
  resource_specs JSONB NOT NULL,
  gpu_count INT,
  gpu_type VARCHAR(50),
  batch_size INT,
  learning_rate FLOAT,
  epoch INT DEFAULT 0,
  max_epochs INT,
  iteration INT DEFAULT 0,
  max_iterations INT,
  progress_percent FLOAT DEFAULT 0,
  estimated_completion TIMESTAMP,
  created_by UUID NOT NULL REFERENCES users(id),
  started_at TIMESTAMP,
  completed_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_training_jobs_organization_id ON training_jobs(organization_id);
CREATE INDEX idx_training_jobs_model_id ON training_jobs(model_id);
CREATE INDEX idx_training_jobs_status ON training_jobs(status);
CREATE INDEX idx_training_jobs_created_at ON training_jobs(created_at);
```

### training_metrics
```sql
CREATE TABLE training_metrics (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  training_job_id UUID NOT NULL REFERENCES training_jobs(id) ON DELETE CASCADE,
  metric_name VARCHAR(255) NOT NULL,
  step INT NOT NULL,
  value FLOAT NOT NULL,
  timestamp TIMESTAMP NOT NULL,
  
  UNIQUE(training_job_id, metric_name, step)
);

CREATE INDEX idx_training_metrics_training_job_id ON training_metrics(training_job_id);
CREATE INDEX idx_training_metrics_timestamp ON training_metrics(timestamp);
```

---

## Simulation Tables

### simulations
```sql
CREATE TABLE simulations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES organizations(id),
  world_id UUID NOT NULL REFERENCES worlds(id),
  name VARCHAR(255) NOT NULL,
  status VARCHAR(50) NOT NULL DEFAULT 'stopped', -- running, paused, stopped, completed
  config JSONB NOT NULL,
  physics_config JSONB DEFAULT '{}',
  duration_seconds INT,
  real_time_factor FLOAT DEFAULT 1.0,
  current_timestep INT DEFAULT 0,
  max_timestep INT,
  fps INT DEFAULT 30,
  world_state JSONB, -- Current state snapshot
  created_by UUID NOT NULL REFERENCES users(id),
  started_at TIMESTAMP,
  completed_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_simulations_organization_id ON simulations(organization_id);
CREATE INDEX idx_simulations_world_id ON simulations(world_id);
CREATE INDEX idx_simulations_status ON simulations(status);
```

### simulation_snapshots
```sql
CREATE TABLE simulation_snapshots (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  simulation_id UUID NOT NULL REFERENCES simulations(id) ON DELETE CASCADE,
  timestep INT NOT NULL,
  world_state JSONB NOT NULL,
  agents_state JSONB NOT NULL,
  metrics JSONB DEFAULT '{}',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE(simulation_id, timestep)
);

CREATE INDEX idx_simulation_snapshots_simulation_id ON simulation_snapshots(simulation_id);
```

---

## Agent Tables

### agents
```sql
CREATE TABLE agents (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES organizations(id),
  name VARCHAR(255) NOT NULL,
  description TEXT,
  policy_model_id UUID REFERENCES models(id),
  memory_config JSONB DEFAULT '{}',
  tools JSONB DEFAULT '[]',
  action_space JSONB NOT NULL,
  observation_space JSONB NOT NULL,
  config JSONB DEFAULT '{}',
  status VARCHAR(50) NOT NULL DEFAULT 'idle', -- idle, running, training, error
  version INT NOT NULL DEFAULT 1,
  created_by UUID NOT NULL REFERENCES users(id),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_agents_organization_id ON agents(organization_id);
CREATE INDEX idx_agents_policy_model_id ON agents(policy_model_id);
```

### agent_memories
```sql
CREATE TABLE agent_memories (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  agent_id UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
  memory_type VARCHAR(50) NOT NULL, -- short_term, long_term, episodic
  content TEXT NOT NULL,
  embedding VECTOR(1536), -- For semantic search
  importance FLOAT DEFAULT 0.5,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  accessed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_agent_memories_agent_id ON agent_memories(agent_id);
CREATE INDEX idx_agent_memories_memory_type ON agent_memories(memory_type);
```

---

## Asset Tables

### assets
```sql
CREATE TABLE assets (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES organizations(id),
  name VARCHAR(255) NOT NULL,
  description TEXT,
  asset_type VARCHAR(50) NOT NULL, -- model, texture, material, script, prefab, environment
  file_path TEXT NOT NULL,
  file_size BIGINT,
  file_hash VARCHAR(64),
  thumbnail_url TEXT,
  metadata JSONB DEFAULT '{}',
  tags TEXT[] DEFAULT '{}',
  version INT NOT NULL DEFAULT 1,
  visibility VARCHAR(50) NOT NULL DEFAULT 'private',
  created_by UUID NOT NULL REFERENCES users(id),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_assets_organization_id ON assets(organization_id);
CREATE INDEX idx_assets_asset_type ON assets(asset_type);
CREATE INDEX idx_assets_tags ON assets USING GIN(tags);
```

---

## Collaboration Tables

### world_comments
```sql
CREATE TABLE world_comments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  world_id UUID NOT NULL REFERENCES worlds(id) ON DELETE CASCADE,
  author_id UUID NOT NULL REFERENCES users(id),
  parent_comment_id UUID REFERENCES world_comments(id) ON DELETE CASCADE,
  content TEXT NOT NULL,
  mentions UUID[] DEFAULT '{}',
  resolved BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_world_comments_world_id ON world_comments(world_id);
CREATE INDEX idx_world_comments_author_id ON world_comments(author_id);
```

### activity_log
```sql
CREATE TABLE activity_log (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  organization_id UUID NOT NULL REFERENCES organizations(id),
  resource_type VARCHAR(100) NOT NULL,
  resource_id UUID NOT NULL,
  action VARCHAR(50) NOT NULL,
  changes JSONB DEFAULT '{}',
  ip_address VARCHAR(45),
  user_agent TEXT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_activity_log_user_id ON activity_log(user_id);
CREATE INDEX idx_activity_log_organization_id ON activity_log(organization_id);
CREATE INDEX idx_activity_log_resource_type ON activity_log(resource_type);
CREATE INDEX idx_activity_log_created_at ON activity_log(created_at);
```

---

## Workflow & Orchestration Tables

### workflows
```sql
CREATE TABLE workflows (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES organizations(id),
  name VARCHAR(255) NOT NULL,
  description TEXT,
  definition JSONB NOT NULL,
  version INT NOT NULL DEFAULT 1,
  status VARCHAR(50) NOT NULL DEFAULT 'draft', -- draft, published, archived
  created_by UUID NOT NULL REFERENCES users(id),
  published_by UUID REFERENCES users(id),
  published_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_workflows_organization_id ON workflows(organization_id);
```

### workflow_runs
```sql
CREATE TABLE workflow_runs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  workflow_id UUID NOT NULL REFERENCES workflows(id),
  triggered_by UUID NOT NULL REFERENCES users(id),
  status VARCHAR(50) NOT NULL DEFAULT 'pending', -- pending, running, succeeded, failed
  input JSONB,
  output JSONB,
  error TEXT,
  started_at TIMESTAMP,
  completed_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_workflow_runs_workflow_id ON workflow_runs(workflow_id);
CREATE INDEX idx_workflow_runs_status ON workflow_runs(status);
```

---

## Billing & Subscription Tables

### usage_metrics
```sql
CREATE TABLE usage_metrics (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES organizations(id),
  metric_name VARCHAR(100) NOT NULL,
  metric_type VARCHAR(50) NOT NULL, -- counter, gauge, histogram
  value FLOAT NOT NULL,
  unit VARCHAR(50),
  billing_period DATE NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  
  UNIQUE(organization_id, metric_name, billing_period)
);

CREATE INDEX idx_usage_metrics_organization_id ON usage_metrics(organization_id);
CREATE INDEX idx_usage_metrics_billing_period ON usage_metrics(billing_period);
```

### invoices
```sql
CREATE TABLE invoices (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID NOT NULL REFERENCES organizations(id),
  invoice_number VARCHAR(50) NOT NULL UNIQUE,
  stripe_invoice_id VARCHAR(255),
  amount_cents INT NOT NULL,
  currency VARCHAR(3) NOT NULL DEFAULT 'USD',
  status VARCHAR(50) NOT NULL DEFAULT 'draft', -- draft, sent, paid, failed, refunded
  due_date DATE,
  issued_at TIMESTAMP,
  paid_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_invoices_organization_id ON invoices(organization_id);
CREATE INDEX idx_invoices_status ON invoices(status);
```

---

## Indexes Summary

Key indexing strategy:
- Foreign keys always indexed
- Frequently filtered columns indexed (status, visibility, type)
- Date/time columns for range queries indexed
- UNIQUE constraints indexed
- Tags/arrays use GIN indexes
- Vector columns for similarity search

---

## Partitioning Strategy

For very large tables:
- `training_metrics`: Partition by `training_job_id` for faster queries
- `activity_log`: Partition by `created_at` (monthly) for archival
- `dataset_records`: Partition by `dataset_id` for large datasets

---

## Views for Common Queries

```sql
CREATE VIEW user_organizations AS
SELECT 
  u.id AS user_id,
  o.id AS organization_id,
  o.name,
  om.role
FROM users u
JOIN organization_members om ON u.id = om.user_id
JOIN organizations o ON om.organization_id = o.id;

CREATE VIEW world_statistics AS
SELECT
  w.id,
  w.name,
  COUNT(DISTINCT s.id) AS scene_count,
  COUNT(DISTINCT wc.id) AS comment_count,
  SUM(s.size_bytes) AS total_size
FROM worlds w
LEFT JOIN scenes s ON w.id = s.world_id
LEFT JOIN world_comments wc ON w.id = wc.world_id
GROUP BY w.id, w.name;
```

---

**Schema Version**: 1.0  
**Last Updated**: 2026-06-19
