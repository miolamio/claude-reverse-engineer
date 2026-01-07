# Specification Generation Task

Generate comprehensive specifications for this application.

## Analysis Summary

**Technology Stack:**
{tech_stack_json}

**API Routes:** {routes_count} endpoints
{routes_sample}

**UI Components:** {components_count} components
{components_sample}

**Database:**
{database_json}

## Your Tasks

### 1. Create app_spec.txt

Write a comprehensive specification file at {output_dir}/app_spec.txt with:

```xml
<project_specification>
  <project_name>{project_name}</project_name>
  
  <overview>
    [Detailed description of what the application does]
  </overview>
  
  <technology_stack>
    [Complete tech stack with versions]
  </technology_stack>
  
  <core_features>
    [All features organized by category]
  </core_features>
  
  <database_schema>
    [Tables, fields, relationships]
  </database_schema>
  
  <api_endpoints_summary>
    [All endpoints organized by category]
  </api_endpoints_summary>
  
  <ui_layout>
    [UI structure and components]
  </ui_layout>
</project_specification>
```

### 2. Create {feature_file_name}

Write a comprehensive test suite at {output_dir}/{feature_file_name} with sufficient test cases to fully cover the application.

**Format: {output_format}**

{format_example}

**Requirements:**
- Create as many test cases as needed to fully cover all functionality
- Mix of "functional" and "style" categories
- Cover every API endpoint
- Cover every UI component
- Include edge cases
- All marked "passes": true (existing code works)

Use the Write tool to create both files.
