# Phase 3 Implementation - Data Storage, Datasets & Embeddings

**Status**: In Progress  
**Target Duration**: Weeks 5-8  
**Date Started**: 2026-06-19

## Overview

Phase 3 implements the data infrastructure layer:
- **Storage Service**: S3-compatible file storage
- **Datasets Service**: Dataset management with versioning
- **Embeddings Service**: Vector embeddings and semantic search
- **World Models Service**: Foundation for training infrastructure

## Implementation Details

### 1. Storage Service

**Location**: `services/storage/`

#### Features
- S3-compatible object storage interface
- File upload/download with multipart support
- Asset versioning and metadata
- Access control and permissions
- Quota management per organization

#### Key Capabilities
```python
# Upload file
POST /storage/upload
- multipart/form-data
- Auto-versioning
- Duplicate detection
- Compression support

# Download file
GET /storage/{file_id}/download
- Resume support
- Streaming
- Range requests

# List files
GET /storage/list
- Filtering by type
- Pagination
- Sorting options
```

### 2. Datasets Service

**Location**: `services/datasets/`

#### Database Models
- `Dataset` - Dataset metadata and properties
- `DatasetVersion` - Version history and tracking
- `DatasetValidation` - Quality validation results
- `DatasetSplit` - Train/test/val splits

#### Features
- Dataset versioning and history
- Data validation and quality scoring
- Automatic train/test splitting
- Metadata extraction
- Data lineage tracking

#### Supported Formats
- Images (PNG, JPEG, WebP, TIFF)
- Video (MP4, H264, WebM)
- Point Clouds (PLY, PCD, LAZ)
- Meshes (OBJ, FBX, GLTF, USD)
- Text (TXT, JSON, CSV, Parquet)
- Sensor Data (HDF5, NPZ, TFRecord)
- Motion Capture (BVH, FBX, C3D)

#### Endpoints
```
GET    /datasets                 # List datasets
POST   /datasets                 # Create dataset
GET    /datasets/{id}            # Get dataset
PATCH  /datasets/{id}            # Update dataset
DELETE /datasets/{id}            # Delete dataset
POST   /datasets/{id}/upload     # Upload files
GET    /datasets/{id}/records    # List records
POST   /datasets/{id}/validate   # Run validation
POST   /datasets/{id}/split      # Create splits
GET    /datasets/{id}/versions   # Get versions
```

### 3. Embeddings Service

**Location**: `services/embeddings/`

#### Features
- Generate vector embeddings from text/images
- Semantic similarity search
- Vector database integration (Qdrant)
- Batch processing support
- Caching and optimization

#### Supported Embedding Models
- Sentence Transformers (text)
- CLIP (image + text)
- OpenAI embedding (text)
- Custom fine-tuned models

#### Endpoints
```
POST   /embeddings/encode        # Generate embeddings
POST   /embeddings/search        # Semantic search
POST   /embeddings/batch         # Batch processing
GET    /embeddings/models        # List available models
```

### 4. World Models Service

**Location**: `services/world-models/`

#### Database Models
- `Model` - World model definitions
- `TrainingJob` - Training job tracking
- `Checkpoint` - Model checkpoints
- `ModelDeployment` - Deployed instances

#### Supported Architectures
- Dreamer V1, V2, V3
- Planet
- Genie
- V-JEPA, JEPA
- Latent Diffusion
- Diffusion Transformers
- Transformers
- RSSM
- NeRF
- Gaussian Splats
- Custom architectures

#### Training Infrastructure
```
POST   /training/jobs            # Create training job
GET    /training/jobs/{id}       # Get job status
PATCH  /training/jobs/{id}       # Update job (pause/resume)
DELETE /training/jobs/{id}       # Cancel job
GET    /training/jobs/{id}/logs  # Get training logs
GET    /training/jobs/{id}/metrics # Get metrics
```

#### Deployment
```
POST   /deployments              # Deploy model
GET    /deployments/{id}         # Get deployment
PATCH  /deployments/{id}/scale   # Scale replicas
GET    /deployments/{id}/metrics # Get metrics
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     API Gateway                             │
└──────────────┬──────────────────────────────────────────────┘
               │
    ┌──────────┼──────────┬─────────────┬──────────────┐
    │          │          │             │              │
    ↓          ↓          ↓             ↓              ↓
┌─────────┐ ┌────────┐ ┌───────────┐ ┌──────────────┐ ┌────────────┐
│Storage  │ │Datasets│ │Embeddings │ │World Models  │ │(Phase 4+)  │
│Service  │ │Service │ │Service    │ │Service       │ │Simulation  │
└─────────┘ └────────┘ └───────────┘ └──────────────┘ └────────────┘
     │          │          │             │
     └──────────┼──────────┼─────────────┘
                │          │
           ┌────┴──────────┴────┐
           │                    │
           ↓                    ↓
       PostgreSQL          Qdrant (Vector DB)
       (Primary DB)        (Embeddings)
           
           Also connected to:
           - S3-compatible storage
           - Redis cache
           - Kubernetes for training jobs
```

## Data Flow

### Dataset Ingestion
```
User uploads dataset
    ↓
Storage Service receives files
    ↓
Dataset Service creates metadata
    ↓
Validation pipeline runs
    ↓
Quality scores assigned
    ↓
Data lineage recorded
    ↓
Ready for training
```

### Training Pipeline
```
User creates training job
    ↓
World Models Service receives config
    ↓
Dataset fetched from Datasets Service
    ↓
Training job queued
    ↓
Kubernetes pod created
    ↓
Model trains (Dreamer, Genie, etc.)
    ↓
Checkpoints saved periodically
    ↓
Metrics collected and streamed
    ↓
Job completes or fails
```

## Deployment

### Docker Compose
```bash
# Add to docker-compose.dev.yml
# Storage Service (MinIO for S3-compatible)
# Qdrant Service (Vector DB)
# Additional services
```

### Kubernetes
```bash
# Deploy Storage Service
kubectl apply -f infrastructure/kubernetes/base/storage-deployment.yaml

# Deploy Datasets Service
kubectl apply -f infrastructure/kubernetes/base/datasets-deployment.yaml

# Deploy Embeddings Service
kubectl apply -f infrastructure/kubernetes/base/embeddings-deployment.yaml

# Deploy World Models Service
kubectl apply -f infrastructure/kubernetes/base/world-models-deployment.yaml
```

## Integration Points

### With Auth Service
- All API calls require JWT token
- Organization verification
- Permission checks

### With Users Service
- Track which user created dataset/model
- User preferences for training
- Usage quotas

### With Gateway
- Route dataset uploads to Storage Service
- Route training requests to World Models Service
- Load balance inference requests

## Performance Targets

| Component | Target |
|-----------|--------|
| File Upload | < 50MB/s |
| File Download | < 100MB/s |
| Dataset Validation | 10K records/sec |
| Embeddings Generation | 100 texts/sec |
| Training Job Start | < 30s |
| Training Metrics Update | < 1s |
| Model Inference | < 500ms |

## Testing Strategy

### Unit Tests
- Storage operations (upload, download, delete)
- Dataset validation logic
- Embedding generation
- Training job state management

### Integration Tests
- End-to-end dataset ingestion
- Training pipeline execution
- Deployment lifecycle

### Performance Tests
- Large file upload/download
- Bulk validation
- Concurrent training jobs
- Vector search performance

## Next Steps (Phase 4)

- Simulation Engine
- Physics simulation
- Rendering engine
- Multi-agent support

---

**Phase 3 Target**: Complete by end of Week 8
