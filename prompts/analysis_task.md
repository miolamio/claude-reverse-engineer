# Code Analysis Task - Detailed Instructions

**Project:** {project_path}
**Output:** {output_dir}/code_analysis.json

**CRITICAL:** This analysis must be complete and accurate. Missing information means incomplete specifications.

---

## STEP 1: Project Structure Discovery (MANDATORY)

**Start here to understand the project layout:**

```bash
# 1. See project root
ls -la {project_path}

# 2. Get directory tree (exclude node_modules)
tree -L 3 -I 'node_modules|.git|dist|build' {project_path}

# 3. Find all package/dependency files
find {project_path} -name "package.json" -o -name "requirements.txt" -o -name "pyproject.toml" -o -name "go.mod"
```

**Document:**
- Root directory structure
- Source code location (src/, app/, etc.)
- Configuration files
- Build/output directories

---

## STEP 2: Technology Stack Detection (CRITICAL)

**Accurately identify ALL technologies:**

```bash
# Frontend framework detection
cat {project_path}/package.json | grep -E "react|vue|angular|svelte|next|nuxt"

# Backend framework detection
cat {project_path}/package.json | grep -E "express|fastify|koa|nest" || \
cat {project_path}/requirements.txt | grep -E "flask|django|fastapi"

# Database and ORM
cat {project_path}/package.json | grep -E "prisma|mongoose|sequelize|typeorm"
find {project_path} -name "schema.prisma" -o -name "*.sql"

# UI libraries
cat {project_path}/package.json | grep -E "tailwind|@mui|bootstrap|chakra"
```

**Required information:**
- Frontend framework and version
- Backend framework and version
- Database type and ORM
- UI component library
- Build tools (Vite, Webpack, etc.)
- Testing frameworks

---

## STEP 3: API Routes Extraction (CRITICAL)

**Find ALL API endpoints - missing routes = incomplete spec:**

```bash
# Express/Node.js routes
grep -r "app\.\(get\|post\|put\|delete\|patch\)" --include="*.js" --include="*.ts" {project_path}

# Next.js API routes
find {project_path} -path "*/pages/api/*" -o -path "*/app/api/*"

# Flask/Python routes
grep -r "@app\.route\|@bp\.route" --include="*.py" {project_path}
```

**For each endpoint, document:**
```json
{{
  "method": "GET|POST|PUT|DELETE|PATCH",
  "path": "/api/users/:id",
  "file": "src/routes/users.ts",
  "auth_required": true,
  "description": "Get user by ID"
}}
```

---

## STEP 4: UI Components Catalog

**Find all reusable components:**

```bash
# React/Vue components
find {project_path} -name "*.jsx" -o -name "*.tsx" -o -name "*.vue" | \
  grep -v node_modules | grep -v dist

# Component directories
ls -la {project_path}/src/components/ 2>/dev/null || \
ls -la {project_path}/components/ 2>/dev/null
```

**For each component:**
```json
{{
  "name": "UserCard",
  "file": "src/components/UserCard.tsx",
  "props": ["user", "onEdit", "onDelete"],
  "description": "Displays user information in a card"
}}
```

---

## STEP 5: Database Schema Analysis

**Extract complete database structure:**

```bash
# Prisma schema
cat {project_path}/prisma/schema.prisma

# SQL migrations
find {project_path} -name "*.sql" -o -path "*/migrations/*"

# MongoDB models
find {project_path} -name "*model*.js" -o -name "*schema*.js" | grep -v node_modules
```

**Document:**
- All tables/collections
- Fields with types
- Relationships (foreign keys)
- Indexes and constraints

---

## STEP 6: Dependencies Analysis

**Catalog all dependencies:**

```bash
# Production dependencies
cat {project_path}/package.json | jq '.dependencies'

# Dev dependencies
cat {project_path}/package.json | jq '.devDependencies'

# Python dependencies
cat {project_path}/requirements.txt
```

---

## STEP 7: Save Complete Analysis (MANDATORY)

**Create {output_dir}/code_analysis.json with this structure:**

```json
{{
  "tech_stack": {{
    "frontend": "React 18.2.0",
    "backend": "Express 4.18.0",
    "database": "PostgreSQL",
    "orm": "Prisma 5.0.0",
    "ui_library": "Tailwind CSS",
    "build_tool": "Vite"
  }},
  "routes": [
    {{
      "method": "GET",
      "path": "/api/users/:id",
      "file": "src/routes/users.ts",
      "auth_required": true
    }}
  ],
  "components": [
    {{
      "name": "UserCard",
      "file": "src/components/UserCard.tsx",
      "props": ["user", "onEdit"]
    }}
  ],
  "database": {{
    "tables": ["users", "posts", "comments"],
    "relationships": [
      "users -> posts (one-to-many)",
      "posts -> comments (one-to-many)"
    ]
  }},
  "file_structure": {{
    "src": ["components", "routes", "utils"],
    "public": ["images", "fonts"]
  }},
  "dependencies": {{
    "production": {{"react": "^18.2.0"}},
    "development": {{"vite": "^4.0.0"}}
  }}
}}
```

---

## VERIFICATION CHECKLIST

Before finishing, verify:

- [ ] All package files read
- [ ] All routes documented
- [ ] All components cataloged
- [ ] Database schema complete
- [ ] File structure mapped
- [ ] Dependencies listed
- [ ] JSON file saved to {output_dir}/code_analysis.json

**Be thorough and systematic. Use Read and ListDir tools extensively.**
