"""
ADAM Pull Request Analyzer

Analyzes pull request patterns, generates intelligent PRs, and provides comprehensive
PR analysis for Hartford Insurance development workflows.
"""

import os
import re
import logging
import asyncio
from typing import Dict, Any, List, Optional, Set, Tuple
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict, Counter
import json
from datetime import datetime, timedelta
import hashlib

from .github_client import ADAMGitHubClient, GitHubConfig


@dataclass
class PullRequestPattern:
    """Represents a detected pull request pattern"""
    pattern_type: str
    frequency: int
    example_titles: List[str]
    common_files: List[str]
    average_size: int
    approval_time_avg: Optional[float]
    success_rate: float


@dataclass
class PRQualityMetric:
    """Represents PR quality metrics"""
    metric_name: str
    value: float
    benchmark: str
    status: str  # "good", "warning", "poor"
    description: str
    improvement_suggestion: str


class ADAMPullRequestAnalyzer:
    """
    Production PR analyzer for ADAM with Hartford Insurance development patterns
    
    Capabilities:
    - Analyze historical PR patterns
    - Generate intelligent PR descriptions
    - Assess PR quality and completeness
    - Hartford-specific PR compliance checking
    - Automated PR template generation
    - Integration with Rally work items
    - Code review workflow optimization
    """
    
    def __init__(self, config: GitHubConfig):
        self.config = config
        self.logger = logging.getLogger('adam.pr_analyzer')
        self.github_client = ADAMGitHubClient(config)
        
        # Hartford PR standards and patterns
        self.hartford_pr_standards = {
            "title_patterns": {
                "feature": [r"^(feat|feature)(\([^)]+\))?: .+"],
                "bugfix": [r"^(fix|bugfix)(\([^)]+\))?: .+"],
                "hotfix": [r"^(hotfix)(\([^)]+\))?: .+"],
                "refactor": [r"^(refactor|refact)(\([^)]+\))?: .+"],
                "docs": [r"^(docs|doc)(\([^)]+\))?: .+"],
                "test": [r"^(test|tests)(\([^)]+\))?: .+"],
                "chore": [r"^(chore)(\([^)]+\))?: .+"]
            },
            "required_sections": {
                "description": ["## Description", "## Summary", "## What"],
                "changes": ["## Changes", "## What Changed", "## Modifications"],
                "testing": ["## Testing", "## Test Plan", "## QA"],
                "impact": ["## Impact", "## Business Impact", "## Risk Assessment"],
                "rally_link": ["Rally:", "Story:", "Task:", "DE:", "US:"]
            },
            "quality_gates": {
                "min_description_length": 100,
                "max_files_changed": 30,
                "max_lines_changed": 1000,
                "required_reviewers": 2,
                "must_have_tests": True,
                "security_review_threshold": 500  # lines changed
            },
            "compliance_requirements": {
                "pci_compliance": ["pci", "payment", "card", "financial"],
                "sox_compliance": ["financial", "audit", "control", "compliance"],
                "security_review": ["auth", "security", "crypto", "password", "token"],
                "architecture_review": ["architecture", "design", "pattern", "framework"]
            }
        }
        
        # PR template patterns for different types
        self.pr_templates = {
            "feature": """
## Summary
{summary}

## Changes Made
{changes}

## Business Value
{business_value}

## Testing
{testing_plan}

## Risk Assessment
{risk_assessment}

## Rally Information
- Story: {rally_story}
- Acceptance Criteria: {acceptance_criteria}

## Checklist
- [ ] Code follows Hartford coding standards
- [ ] Unit tests added/updated
- [ ] Integration tests passing
- [ ] Documentation updated
- [ ] Security review completed (if applicable)
- [ ] Performance impact assessed
- [ ] Backward compatibility maintained
            """,
            "bugfix": """
## Problem Description
{problem_description}

## Root Cause
{root_cause}

## Solution
{solution_description}

## Testing
{testing_plan}

## Risk Assessment
{risk_assessment}

## Rally Information
- Defect: {rally_defect}
- Severity: {severity}

## Verification
- [ ] Bug reproduced in test environment
- [ ] Fix verified
- [ ] Regression tests added
- [ ] Related areas tested
- [ ] Performance impact assessed
            """,
            "hotfix": """
## Critical Issue
{critical_issue}

## Immediate Impact
{immediate_impact}

## Emergency Fix
{emergency_fix}

## Verification Steps
{verification_steps}

## Post-Deployment Actions
{post_deployment}

## Rally Information
- Critical Defect: {rally_defect}
- Incident: {incident_number}

## Emergency Checklist
- [ ] Critical issue verified
- [ ] Minimal change implemented
- [ ] Testing completed in staging
- [ ] Rollback plan prepared
- [ ] Stakeholders notified
- [ ] Monitoring in place
            """
        }
    
    async def analyze_pr_patterns(self, repo_owner: str, repo_name: str,
                                limit: int = 200) -> Dict[str, Any]:
        """
        Analyze pull request patterns for a repository
        """
        try:
            self.logger.info(f"ADAM analyzing PR patterns for {repo_owner}/{repo_name}")
            
            pr_analysis = {
                "pr_patterns": {},
                "quality_metrics": {},
                "workflow_analysis": {},
                "hartford_compliance": {},
                "recommendations": []
            }
            
            async with self.github_client:
                # Get pull requests
                prs_result = await self.github_client.get_pull_requests(
                    repo_owner, repo_name, "all", limit
                )
                
                if prs_result["status"] != "success":
                    return {"status": "failed", "error": "Failed to fetch pull requests"}
                
                prs = prs_result["data"]
                self.logger.info(f"Analyzing {len(prs)} pull requests")
                
                # Analyze PR patterns
                pr_analysis["pr_patterns"] = await self._analyze_patterns(prs)
                
                # Calculate quality metrics
                pr_analysis["quality_metrics"] = await self._calculate_quality_metrics(prs)
                
                # Analyze workflow efficiency
                pr_analysis["workflow_analysis"] = await self._analyze_workflow(prs)
                
                # Check Hartford compliance
                pr_analysis["hartford_compliance"] = await self._check_hartford_pr_compliance(prs)
                
                # Generate recommendations
                pr_analysis["recommendations"] = self._generate_pr_recommendations(pr_analysis)
            
            return {"status": "success", "data": pr_analysis}
            
        except Exception as e:
            self.logger.error(f"PR pattern analysis failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    async def generate_intelligent_pr(self, changes_summary: Dict[str, Any],
                                    rally_info: Optional[Dict[str, Any]] = None,
                                    pr_type: str = "feature") -> Dict[str, Any]:
        """
        Generate intelligent PR title and description based on changes
        """
        try:
            self.logger.info(f"ADAM generating intelligent PR for {pr_type}")
            
            pr_generation = {
                "title": "",
                "description": "",
                "labels": [],
                "reviewers": [],
                "template_used": pr_type,
                "compliance_check": {},
                "estimated_review_time": ""
            }
            
            # Generate PR title
            pr_generation["title"] = self._generate_pr_title(changes_summary, pr_type)
            
            # Generate PR description
            pr_generation["description"] = self._generate_pr_description(
                changes_summary, rally_info, pr_type
            )
            
            # Suggest labels
            pr_generation["labels"] = self._suggest_pr_labels(changes_summary, pr_type)
            
            # Suggest reviewers
            pr_generation["reviewers"] = self._suggest_reviewers(changes_summary)
            
            # Compliance check
            pr_generation["compliance_check"] = self._check_pr_compliance(
                pr_generation["title"], pr_generation["description"], changes_summary
            )
            
            # Estimate review time
            pr_generation["estimated_review_time"] = self._estimate_review_time(changes_summary)
            
            return {"status": "success", "data": pr_generation}
            
        except Exception as e:
            self.logger.error(f"Intelligent PR generation failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    async def analyze_pr_quality(self, pr_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze the quality of a specific pull request
        """
        try:
            quality_analysis = {
                "overall_score": 0.0,
                "quality_metrics": [],
                "compliance_check": {},
                "improvement_suggestions": [],
                "risk_assessment": {}
            }
            
            # Analyze PR components
            title_quality = self._assess_title_quality(pr_data.get("title", ""))
            description_quality = self._assess_description_quality(pr_data.get("body", ""))
            size_quality = self._assess_pr_size(pr_data)
            
            # Calculate quality metrics
            quality_metrics = [
                PRQualityMetric(
                    metric_name="Title Quality",
                    value=title_quality["score"],
                    benchmark="0.8",
                    status=title_quality["status"],
                    description="PR title follows Hartford naming conventions",
                    improvement_suggestion=title_quality["suggestion"]
                ),
                PRQualityMetric(
                    metric_name="Description Quality",
                    value=description_quality["score"],
                    benchmark="0.7",
                    status=description_quality["status"],
                    description="PR description completeness and clarity",
                    improvement_suggestion=description_quality["suggestion"]
                ),
                PRQualityMetric(
                    metric_name="Change Size",
                    value=size_quality["score"],
                    benchmark="0.6",
                    status=size_quality["status"],
                    description="PR size appropriateness for review",
                    improvement_suggestion=size_quality["suggestion"]
                )
            ]
            
            quality_analysis["quality_metrics"] = [metric.__dict__ for metric in quality_metrics]
            
            # Calculate overall score
            total_score = sum(metric.value for metric in quality_metrics)
            quality_analysis["overall_score"] = total_score / len(quality_metrics)
            
            # Compliance check
            quality_analysis["compliance_check"] = self._check_pr_compliance(
                pr_data.get("title", ""), 
                pr_data.get("body", ""), 
                {"files_changed": pr_data.get("changed_files", 0)}
            )
            
            return {"status": "success", "data": quality_analysis}
            
        except Exception as e:
            self.logger.error(f"PR quality analysis failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    async def _analyze_patterns(self, prs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze patterns in pull requests"""
        try:
            patterns_analysis = {
                "title_patterns": {},
                "size_patterns": {},
                "timing_patterns": {},
                "author_patterns": {},
                "file_patterns": {}
            }
            
            # Analyze title patterns
            title_types = defaultdict(list)
            for pr in prs:
                title = pr.get("title", "").lower()
                pr_type = self._classify_pr_type(title)
                title_types[pr_type].append(pr)
            
            for pr_type, pr_list in title_types.items():
                if len(pr_list) > 0:
                    patterns_analysis["title_patterns"][pr_type] = {
                        "count": len(pr_list),
                        "percentage": len(pr_list) / len(prs) * 100,
                        "example_titles": [pr["title"] for pr in pr_list[:3]],
                        "average_size": sum(pr.get("changed_files", 0) for pr in pr_list) / len(pr_list)
                    }
            
            # Analyze size patterns
            sizes = [pr.get("changed_files", 0) for pr in prs if pr.get("changed_files")]
            if sizes:
                patterns_analysis["size_patterns"] = {
                    "average_files_changed": sum(sizes) / len(sizes),
                    "median_files_changed": sorted(sizes)[len(sizes) // 2],
                    "large_prs_count": len([s for s in sizes if s > 20]),
                    "small_prs_count": len([s for s in sizes if s <= 5])
                }
            
            # Analyze timing patterns
            created_times = []
            for pr in prs:
                if pr.get("created_at"):
                    try:
                        created_time = datetime.fromisoformat(pr["created_at"].replace('Z', '+00:00'))
                        created_times.append(created_time)
                    except:
                        continue
            
            if created_times:
                # Group by day of week
                day_counts = Counter(dt.weekday() for dt in created_times)
                patterns_analysis["timing_patterns"] = {
                    "most_active_day": max(day_counts.items(), key=lambda x: x[1])[0],
                    "day_distribution": dict(day_counts),
                    "total_prs_analyzed": len(created_times)
                }
            
            return patterns_analysis
            
        except Exception as e:
            self.logger.error(f"Pattern analysis failed: {str(e)}")
            return {}
    
    def _classify_pr_type(self, title: str) -> str:
        """Classify PR type based on title"""
        title_lower = title.lower()
        
        for pr_type, patterns in self.hartford_pr_standards["title_patterns"].items():
            for pattern in patterns:
                if re.match(pattern, title_lower):
                    return pr_type
        
        # Fallback classification based on keywords
        if any(keyword in title_lower for keyword in ["fix", "bug", "issue", "error"]):
            return "bugfix"
        elif any(keyword in title_lower for keyword in ["feat", "feature", "add", "implement"]):
            return "feature"
        elif any(keyword in title_lower for keyword in ["refactor", "clean", "improve"]):
            return "refactor"
        elif any(keyword in title_lower for keyword in ["doc", "readme", "comment"]):
            return "docs"
        elif any(keyword in title_lower for keyword in ["test", "spec"]):
            return "test"
        else:
            return "other"
    
    async def _calculate_quality_metrics(self, prs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate PR quality metrics"""
        try:
            quality_metrics = {
                "average_description_length": 0.0,
                "prs_with_good_descriptions": 0,
                "title_compliance_rate": 0.0,
                "size_distribution": {},
                "review_metrics": {}
            }
            
            # Description quality analysis
            descriptions = []
            good_descriptions = 0
            
            for pr in prs:
                description = pr.get("body", "") or ""
                descriptions.append(len(description))
                
                if self._is_good_description(description):
                    good_descriptions += 1
            
            if descriptions:
                quality_metrics["average_description_length"] = sum(descriptions) / len(descriptions)
                quality_metrics["prs_with_good_descriptions"] = good_descriptions / len(descriptions) * 100
            
            # Title compliance
            compliant_titles = 0
            for pr in prs:
                title = pr.get("title", "")
                if self._is_compliant_title(title):
                    compliant_titles += 1
            
            quality_metrics["title_compliance_rate"] = compliant_titles / len(prs) * 100 if prs else 0
            
            # Size distribution
            sizes = [pr.get("changed_files", 0) for pr in prs if pr.get("changed_files")]
            if sizes:
                quality_metrics["size_distribution"] = {
                    "small": len([s for s in sizes if s <= 5]),
                    "medium": len([s for s in sizes if 5 < s <= 20]),
                    "large": len([s for s in sizes if 20 < s <= 50]),
                    "extra_large": len([s for s in sizes if s > 50])
                }
            
            return quality_metrics
            
        except Exception as e:
            self.logger.error(f"Quality metrics calculation failed: {str(e)}")
            return {}
    
    def _is_good_description(self, description: str) -> bool:
        """Determine if a PR description meets quality standards"""
        if len(description) < self.hartford_pr_standards["quality_gates"]["min_description_length"]:
            return False
        
        # Check for required sections
        required_sections = self.hartford_pr_standards["required_sections"]
        sections_found = 0
        
        for section_type, section_patterns in required_sections.items():
            for pattern in section_patterns:
                if pattern.lower() in description.lower():
                    sections_found += 1
                    break
        
        # At least 3 out of 5 required sections
        return sections_found >= 3
    
    def _is_compliant_title(self, title: str) -> bool:
        """Check if title follows Hartford naming conventions"""
        for pr_type, patterns in self.hartford_pr_standards["title_patterns"].items():
            for pattern in patterns:
                if re.match(pattern, title, re.IGNORECASE):
                    return True
        return False
    
    async def _analyze_workflow(self, prs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze PR workflow efficiency"""
        try:
            workflow_analysis = {
                "average_time_to_merge": 0.0,
                "review_efficiency": {},
                "bottlenecks": [],
                "success_rate": 0.0
            }
            
            merge_times = []
            merged_prs = 0
            
            for pr in prs:
                if pr.get("merged_at") and pr.get("created_at"):
                    try:
                        created = datetime.fromisoformat(pr["created_at"].replace('Z', '+00:00'))
                        merged = datetime.fromisoformat(pr["merged_at"].replace('Z', '+00:00'))
                        merge_time = (merged - created).total_seconds() / 3600  # hours
                        merge_times.append(merge_time)
                        merged_prs += 1
                    except:
                        continue
            
            if merge_times:
                workflow_analysis["average_time_to_merge"] = sum(merge_times) / len(merge_times)
            
            workflow_analysis["success_rate"] = merged_prs / len(prs) * 100 if prs else 0
            
            return workflow_analysis
            
        except Exception as e:
            self.logger.error(f"Workflow analysis failed: {str(e)}")
            return {}
    
    async def _check_hartford_pr_compliance(self, prs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Check PRs against Hartford compliance requirements"""
        try:
            compliance_check = {
                "compliance_rate": 0.0,
                "common_violations": [],
                "security_reviews_required": 0,
                "compliance_by_type": {}
            }
            
            compliant_prs = 0
            security_reviews = 0
            violations = defaultdict(int)
            
            for pr in prs:
                is_compliant = True
                title = pr.get("title", "")
                description = pr.get("body", "") or ""
                
                # Check title compliance
                if not self._is_compliant_title(title):
                    violations["non_compliant_title"] += 1
                    is_compliant = False
                
                # Check description quality
                if not self._is_good_description(description):
                    violations["poor_description"] += 1
                    is_compliant = False
                
                # Check for security review requirement
                if self._requires_security_review(title, description):
                    security_reviews += 1
                
                if is_compliant:
                    compliant_prs += 1
            
            compliance_check["compliance_rate"] = compliant_prs / len(prs) * 100 if prs else 0
            compliance_check["security_reviews_required"] = security_reviews
            compliance_check["common_violations"] = [
                {"violation": k, "count": v} for k, v in violations.most_common(5)
            ]
            
            return compliance_check
            
        except Exception as e:
            self.logger.error(f"Hartford compliance check failed: {str(e)}")
            return {}
    
    def _requires_security_review(self, title: str, description: str) -> bool:
        """Determine if PR requires security review"""
        combined_text = (title + " " + description).lower()
        
        security_keywords = self.hartford_pr_standards["compliance_requirements"]["security_review"]
        return any(keyword in combined_text for keyword in security_keywords)
    
    def _generate_pr_recommendations(self, pr_analysis: Dict[str, Any]) -> List[str]:
        """Generate PR workflow recommendations"""
        recommendations = []
        
        # Quality recommendations
        quality_metrics = pr_analysis.get("quality_metrics", {})
        compliance_rate = pr_analysis.get("hartford_compliance", {}).get("compliance_rate", 0)
        
        if compliance_rate < 80:
            recommendations.append("Improve PR title and description compliance with Hartford standards")
        
        description_quality = quality_metrics.get("prs_with_good_descriptions", 0)
        if description_quality < 70:
            recommendations.append("Implement PR templates to improve description quality")
        
        # Workflow recommendations
        workflow = pr_analysis.get("workflow_analysis", {})
        avg_merge_time = workflow.get("average_time_to_merge", 0)
        
        if avg_merge_time > 72:  # More than 3 days
            recommendations.append("Optimize review process to reduce time to merge")
        
        success_rate = workflow.get("success_rate", 0)
        if success_rate < 80:
            recommendations.append("Investigate causes of PR failures and implement preventive measures")
        
        return recommendations
    
    def _generate_pr_title(self, changes_summary: Dict[str, Any], pr_type: str) -> str:
        """Generate intelligent PR title"""
        # Extract key information
        files_changed = changes_summary.get("files_changed", [])
        primary_component = self._identify_primary_component(files_changed)
        change_scope = changes_summary.get("scope", "general")
        
        # Generate title based on type
        if pr_type == "feature":
            return f"feat({primary_component}): add {change_scope} functionality"
        elif pr_type == "bugfix":
            return f"fix({primary_component}): resolve {change_scope} issue"
        elif pr_type == "hotfix":
            return f"hotfix({primary_component}): critical {change_scope} fix"
        elif pr_type == "refactor":
            return f"refactor({primary_component}): improve {change_scope} implementation"
        else:
            return f"{pr_type}({primary_component}): {change_scope} updates"
    
    def _identify_primary_component(self, files_changed: List[str]) -> str:
        """Identify the primary component affected by changes"""
        if not files_changed:
            return "core"
        
        # Analyze file paths to determine component
        components = defaultdict(int)
        
        for file_path in files_changed:
            path_parts = file_path.split('/')
            for part in path_parts:
                if part in ['controller', 'service', 'repository', 'model', 'api', 'web', 'ui']:
                    components[part] += 1
        
        if components:
            return max(components.items(), key=lambda x: x[1])[0]
        
        # Fallback to directory name
        if files_changed:
            first_file = files_changed[0]
            if '/' in first_file:
                return first_file.split('/')[0]
        
        return "core"
    
    def _generate_pr_description(self, changes_summary: Dict[str, Any], 
                               rally_info: Optional[Dict[str, Any]], pr_type: str) -> str:
        """Generate intelligent PR description"""
        template = self.pr_templates.get(pr_type, self.pr_templates["feature"])
        
        # Extract information for template
        template_vars = {
            "summary": changes_summary.get("summary", "Changes implemented as requested"),
            "changes": self._format_changes_list(changes_summary.get("changes", [])),
            "business_value": changes_summary.get("business_value", "Improves system functionality"),
            "testing_plan": self._generate_testing_plan(changes_summary),
            "risk_assessment": self._generate_risk_assessment(changes_summary),
            "rally_story": rally_info.get("story_id", "TBD") if rally_info else "TBD",
            "acceptance_criteria": rally_info.get("acceptance_criteria", "TBD") if rally_info else "TBD"
        }
        
        # Format template
        try:
            return template.format(**template_vars)
        except KeyError as e:
            # Fallback if template variables are missing
            return f"## Summary\n{template_vars['summary']}\n\n## Changes\n{template_vars['changes']}"
    
    def _format_changes_list(self, changes: List[str]) -> str:
        """Format changes list for PR description"""
        if not changes:
            return "- Implementation details to be documented"
        
        return "\n".join(f"- {change}" for change in changes)
    
    def _generate_testing_plan(self, changes_summary: Dict[str, Any]) -> str:
        """Generate testing plan based on changes"""
        testing_plan = ["- Unit tests added/updated for all new functionality"]
        
        if changes_summary.get("api_changes"):
            testing_plan.append("- API integration tests verified")
        
        if changes_summary.get("database_changes"):
            testing_plan.append("- Database migration tested")
        
        if changes_summary.get("ui_changes"):
            testing_plan.append("- UI components tested across browsers")
        
        testing_plan.append("- End-to-end testing completed")
        testing_plan.append("- Performance impact assessed")
        
        return "\n".join(testing_plan)
    
    def _generate_risk_assessment(self, changes_summary: Dict[str, Any]) -> str:
        """Generate risk assessment for PR"""
        risks = []
        
        files_changed = len(changes_summary.get("files_changed", []))
        if files_changed > 20:
            risks.append("**High**: Large number of files changed - increased testing complexity")
        elif files_changed > 10:
            risks.append("**Medium**: Moderate number of files changed")
        else:
            risks.append("**Low**: Limited scope of changes")
        
        if changes_summary.get("database_changes"):
            risks.append("**Medium**: Database schema changes - requires careful migration")
        
        if changes_summary.get("api_changes"):
            risks.append("**Medium**: API changes - potential impact on clients")
        
        if not risks:
            risks.append("**Low**: Standard implementation with minimal risk")
        
        return "\n".join(f"- {risk}" for risk in risks)
    
    def _suggest_pr_labels(self, changes_summary: Dict[str, Any], pr_type: str) -> List[str]:
        """Suggest labels for PR"""
        labels = [pr_type]
        
        if changes_summary.get("database_changes"):
            labels.append("database")
        
        if changes_summary.get("api_changes"):
            labels.append("api")
        
        if changes_summary.get("ui_changes"):
            labels.append("frontend")
        
        if changes_summary.get("security_changes"):
            labels.append("security-review-required")
        
        files_changed = len(changes_summary.get("files_changed", []))
        if files_changed > 20:
            labels.append("large-pr")
        elif files_changed <= 5:
            labels.append("small-pr")
        
        return labels
    
    def _suggest_reviewers(self, changes_summary: Dict[str, Any]) -> List[str]:
        """Suggest reviewers based on changes"""
        reviewers = []
        
        # This would integrate with team structure and expertise mapping
        # For now, provide Hartford-specific reviewer suggestions
        
        if changes_summary.get("security_changes"):
            reviewers.extend(["security-team", "architecture-team"])
        
        if changes_summary.get("database_changes"):
            reviewers.append("dba-team")
        
        if changes_summary.get("api_changes"):
            reviewers.append("api-team")
        
        # Default reviewers
        reviewers.extend(["tech-lead", "senior-developer"])
        
        return list(set(reviewers))  # Remove duplicates
    
    def _check_pr_compliance(self, title: str, description: str, 
                           changes_summary: Dict[str, Any]) -> Dict[str, Any]:
        """Check PR compliance with Hartford standards"""
        compliance = {
            "overall_compliant": True,
            "title_compliant": self._is_compliant_title(title),
            "description_compliant": self._is_good_description(description),
            "size_appropriate": True,
            "security_review_required": False,
            "violations": []
        }
        
        # Check size appropriateness
        files_changed = len(changes_summary.get("files_changed", []))
        max_files = self.hartford_pr_standards["quality_gates"]["max_files_changed"]
        
        if files_changed > max_files:
            compliance["size_appropriate"] = False
            compliance["violations"].append(f"PR too large: {files_changed} files (max: {max_files})")
        
        # Check for security review requirement
        if self._requires_security_review(title, description):
            compliance["security_review_required"] = True
        
        # Overall compliance
        compliance["overall_compliant"] = (
            compliance["title_compliant"] and 
            compliance["description_compliant"] and 
            compliance["size_appropriate"]
        )
        
        return compliance
    
    def _estimate_review_time(self, changes_summary: Dict[str, Any]) -> str:
        """Estimate review time based on changes"""
        files_changed = len(changes_summary.get("files_changed", []))
        
        # Base time estimation
        if files_changed <= 3:
            base_time = "30 minutes"
        elif files_changed <= 10:
            base_time = "1-2 hours"
        elif files_changed <= 20:
            base_time = "2-4 hours"
        else:
            base_time = "4+ hours"
        
        # Adjust for complexity
        if changes_summary.get("security_changes"):
            return f"{base_time} + security review"
        elif changes_summary.get("database_changes"):
            return f"{base_time} + DBA review"
        
        return base_time
    
    def _assess_title_quality(self, title: str) -> Dict[str, Any]:
        """Assess PR title quality"""
        assessment = {
            "score": 0.0,
            "status": "poor",
            "suggestion": "Improve title to follow Hartford conventions"
        }
        
        if not title:
            return assessment
        
        score = 0.0
        
        # Check length
        if 10 <= len(title) <= 72:
            score += 0.3
        
        # Check format compliance
        if self._is_compliant_title(title):
            score += 0.5
        
        # Check descriptiveness
        if len(title.split()) >= 4:
            score += 0.2
        
        assessment["score"] = min(1.0, score)
        
        if assessment["score"] >= 0.8:
            assessment["status"] = "good"
            assessment["suggestion"] = "Title meets quality standards"
        elif assessment["score"] >= 0.6:
            assessment["status"] = "fair"
            assessment["suggestion"] = "Consider improving title format or description"
        else:
            assessment["suggestion"] = "Use format: type(scope): description"
        
        return assessment
    
    def _assess_description_quality(self, description: str) -> Dict[str, Any]:
        """Assess PR description quality"""
        assessment = {
            "score": 0.0,
            "status": "poor",
            "suggestion": "Add comprehensive PR description"
        }
        
        if not description:
            return assessment
        
        score = 0.0
        
        # Check length
        if len(description) >= self.hartford_pr_standards["quality_gates"]["min_description_length"]:
            score += 0.3
        
        # Check for required sections
        if self._is_good_description(description):
            score += 0.5
        
        # Check for links to Rally
        rally_patterns = self.hartford_pr_standards["required_sections"]["rally_link"]
        if any(pattern.lower() in description.lower() for pattern in rally_patterns):
            score += 0.2
        
        assessment["score"] = min(1.0, score)
        
        if assessment["score"] >= 0.7:
            assessment["status"] = "good"
            assessment["suggestion"] = "Description meets quality standards"
        elif assessment["score"] >= 0.5:
            assessment["status"] = "fair"
            assessment["suggestion"] = "Consider adding more detail and Rally links"
        else:
            assessment["suggestion"] = "Use PR template and include all required sections"
        
        return assessment
    
    def _assess_pr_size(self, pr_data: Dict[str, Any]) -> Dict[str, Any]:
        """Assess PR size appropriateness"""
        assessment = {
            "score": 0.0,
            "status": "poor",
            "suggestion": "Consider breaking into smaller PRs"
        }
        
        files_changed = pr_data.get("changed_files", 0)
        additions = pr_data.get("additions", 0)
        
        # Score based on size
        if files_changed <= 5:
            assessment["score"] = 1.0
            assessment["status"] = "good"
            assessment["suggestion"] = "PR size is appropriate for review"
        elif files_changed <= 15:
            assessment["score"] = 0.7
            assessment["status"] = "fair"
            assessment["suggestion"] = "PR size is manageable but could be smaller"
        elif files_changed <= 30:
            assessment["score"] = 0.4
            assessment["status"] = "poor"
            assessment["suggestion"] = "Consider breaking into smaller PRs for easier review"
        else:
            assessment["score"] = 0.2
            assessment["status"] = "poor"
            assessment["suggestion"] = "PR is too large - break into multiple smaller PRs"
        
        # Adjust for line changes
        if additions > 1000:
            assessment["score"] *= 0.7
            assessment["suggestion"] += " (large number of line changes detected)"
        
        return assessment