# Amazon Bedrock RAG Setup Guide

## Overview

This guide explains how to configure Amazon Bedrock Knowledge Base for the "Back to Traditional" RAG implementation.

## Prerequisites

1. **AWS Account** with access to Amazon Bedrock
2. **AWS CLI** configured with appropriate credentials
3. **IAM Permissions** for:
   - Amazon Bedrock (bedrock-agent-runtime, bedrock-runtime)
   - Amazon OpenSearch Serverless (for vector storage)
   - Amazon S3 (for knowledge base data)

## Step 1: Prepare Knowledge Base Data

### 1.1 Organize Markdown Files

Ensure all 15 craft knowledge.md files are in their respective directories:

```
data/crafts/
├── thanjavur_doll/knowledge.md
├── arumbavur_wood_carving/knowledge.md
├── nachiarkoil_kuthuvilakku/knowledge.md
├── mahabalipuram_stone_sculpture/knowledge.md
├── pattamadai_pai/knowledge.md
├── toda_embroidery/knowledge.md
├── thanjavur_painting/knowledge.md
├── thanjavur_veenai/knowledge.md
├── chettinad_kottan/knowledge.md
├── madurai_sungudi/knowledge.md
├── bhavani_jamakkalam/knowledge.md
├── kallakurichi_wood_carving/knowledge.md
├── karuppur_kalamkari/knowledge.md
├── temple_jewellery_nagercoil/knowledge.md
└── thanjavur_netti_works/knowledge.md
```

### 1.2 Upload to S3

Create an S3 bucket and upload the markdown files:

```bash
# Create S3 bucket
aws s3 mb s3://back-to-traditional-knowledge --region us-east-1

# Upload all knowledge files
aws s3 sync data/crafts/ s3://back-to-traditional-knowledge/ \
  --exclude "*" \
  --include "*/knowledge.md" \
  --region us-east-1
```

### 1.3 Add Metadata to S3 Objects

For craft filtering, add metadata to each S3 object:

```bash
# Example for Thanjavur Doll
aws s3api put-object-tagging \
  --bucket back-to-traditional-knowledge \
  --key thanjavur_doll/knowledge.md \
  --tagging 'TagSet=[{Key=craft_id,Value=thanjavur_doll},{Key=craft_name,Value="Thanjavur Doll"},{Key=state,Value="Tamil Nadu"},{Key=district,Value=Thanjavur}]' \
  --region us-east-1
```

Repeat for all 15 crafts with appropriate metadata.

## Step 2: Create OpenSearch Serverless Collection

### 2.1 Create Collection

```bash
aws opensearchserverless create-collection \
  --name tamil-nadu-crafts \
  --type VECTORSEARCH \
  --region us-east-1
```

### 2.2 Configure Access Policy

Create access policy for Bedrock to access the collection.

## Step 3: Create Knowledge Base

### 3.1 Using AWS Console

1. Go to Amazon Bedrock console
2. Navigate to "Knowledge bases"
3. Click "Create knowledge base"
4. Configure:
   - **Name**: `tamil-nadu-traditional-crafts`
   - **Description**: `15 traditional crafts from Tamil Nadu`
   - **IAM Role**: Create new or use existing with Bedrock permissions

### 3.2 Configure Data Source

1. **Data source name**: `tamil-nadu-crafts-s3`
2. **S3 URI**: `s3://back-to-traditional-knowledge/`
3. **Chunking strategy**: Default (300 tokens with 20% overlap)
4. **Metadata configuration**:
   - Enable metadata extraction
   - Add fields: craft_id, craft_name, state, district

### 3.3 Configure Embeddings

1. **Embeddings model**: `amazon.titan-embed-text-v1`
2. **Vector database**: OpenSearch Serverless collection created above
3. **Index name**: `tamil-nadu-crafts-index`

### 3.4 Sync Data

After creation, sync the data source to ingest all markdown files.

## Step 4: Get Knowledge Base ID

After creation, note the Knowledge Base ID from the console (format: `XXXXXXXXXX`).

## Step 5: Configure Backend

### 5.1 Update backend/.env

```bash
# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_actual_access_key
AWS_SECRET_ACCESS_KEY=your_actual_secret_key

# Bedrock Configuration
BEDROCK_KNOWLEDGE_BASE_ID=your_knowledge_base_id_here
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
```

### 5.2 DO NOT COMMIT CREDENTIALS

Ensure `.env` is in `.gitignore`. Never commit AWS credentials to version control.

## Step 6: Test Integration

### 6.1 Check RAG Health

```bash
curl http://localhost:8000/api/health/rag
```

Expected response when configured:
```json
{
  "timestamp": "2026-10-07T...",
  "rag_status": {
    "bedrock_available": true,
    "local_fallback_available": true,
    "bedrock_status": {
      "status": "healthy",
      "knowledge_base_id": "XXXXXXXXXX",
      "model_id": "anthropic.claude-3-sonnet-20240229-v1:0",
      "region": "us-east-1",
      "configured": true
    }
  }
}
```

### 6.2 Test Ask API

```bash
curl -X POST http://localhost:8000/api/ask \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is Thanjavur Doll?",
    "craft_id": "thanjavur_doll"
  }'
```

Expected: Answer with sources from Knowledge Base.

## Step 7: IAM Permissions

### Required IAM Policy

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:Retrieve",
        "bedrock:RetrieveAndGenerate",
        "bedrock:InvokeModel"
      ],
      "Resource": [
        "arn:aws:bedrock:us-east-1:*:knowledge-base/*",
        "arn:aws:bedrock:us-east-1::foundation-model/*"
      ]
    },
    {
      "Effect": "Allow",
      "Action": [
        "aoss:APIAccessAll"
      ],
      "Resource": "arn:aws:aoss:us-east-1:*:collection/*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::back-to-traditional-knowledge",
        "arn:aws:s3:::back-to-traditional-knowledge/*"
      ]
    }
  ]
}
```

## Troubleshooting

### Issue: "Knowledge Base not found"

- Verify `BEDROCK_KNOWLEDGE_BASE_ID` is correct
- Check AWS region matches Knowledge Base region
- Ensure IAM permissions include bedrock:Retrieve

### Issue: "Access Denied"

- Check IAM policy includes required permissions
- Verify AWS credentials are valid
- Check OpenSearch Serverless access policy

### Issue: "No results returned"

- Verify Knowledge Base data source is synced
- Check S3 bucket has correct markdown files
- Ensure metadata is properly configured
- Try without craft_id filter first

### Fallback Mode

If Bedrock is not configured, the system automatically falls back to local knowledge retrieval. Check logs for:

```
⚠ BEDROCK_KNOWLEDGE_BASE_ID not set, using local fallback
```

## Cost Considerations

### Estimated Monthly Costs (Low Usage)

- **Amazon Bedrock**: ~$0.01 per 1,000 input tokens, ~$0.03 per 1,000 output tokens
- **OpenSearch Serverless**: ~$0.24/hour for OCU (compute)
- **S3 Storage**: ~$0.023 per GB per month
- **Embeddings**: Minimal for 15 documents

**Total Estimate**: $10-50/month for development/testing

### Cost Optimization

- Use Bedrock only when needed
- Configure OpenSearch Serverless for minimal OCUs
- Use S3 Intelligent-Tiering for large datasets
- Monitor usage with AWS Cost Explorer

## Security Best Practices

1. **Never commit AWS credentials** to version control
2. **Use IAM roles** in production (not access keys)
3. **Enable CloudTrail** for audit logging
4. **Implement least privilege** IAM policies
5. **Rotate credentials** regularly
6. **Use AWS Secrets Manager** for credential management
7. **Enable S3 bucket encryption**

## Production Deployment

For production:

1. Use **IAM roles** instead of access keys
2. Deploy backend in **AWS Lambda** or **ECS**
3. Use **AWS Secrets Manager** for credentials
4. Enable **CloudWatch** monitoring
5. Implement **API Gateway** rate limiting
6. Use **CloudFront** for frontend CDN
7. Enable **WAF** for security

## Support

- AWS Bedrock Documentation: https://docs.aws.amazon.com/bedrock/
- AWS Support: Create a support case if issues persist
- Internal: Check backend logs for detailed error messages
