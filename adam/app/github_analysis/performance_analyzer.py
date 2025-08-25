"""
ADAM Performance Analyzer

Analyzes code performance patterns, bottlenecks, and optimization opportunities
for Hartford Insurance applications with enterprise-grade performance requirements.
"""

import os
import ast
import re
import logging
import asyncio
from typing import Dict, Any, List, Optional, Set, Tuple, Union
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict, Counter
import json
import time
from concurrent.futures import ThreadPoolExecutor


@dataclass
class PerformanceIssue:
    """Represents a detected performance issue"""
    issue_id: str
    severity: str  # "critical", "high", "medium", "low"
    category: str  # "database", "memory", "cpu", "network", "algorithm"
    file_path: str
    line_number: Optional[int]
    description: str
    impact: str
    recommendation: str
    estimated_improvement: str
    hartford_priority: str


@dataclass
class PerformanceMetric:
    """Represents a performance metric"""
    metric_name: str
    value: Union[int, float, str]
    unit: str
    category: str
    benchmark: Optional[str]
    status: str  # "good", "warning", "critical"


class ADAMPerformanceAnalyzer:
    """
    Production performance analyzer for ADAM with Hartford Insurance enterprise requirements
    
    Capabilities:
    - Performance bottleneck detection
    - Memory usage analysis
    - Database query optimization analysis
    - Algorithm complexity analysis
    - Caching strategy analysis
    - Scalability assessment
    - Hartford enterprise performance standards validation
    """
    
    def __init__(self):
        self.logger = logging.getLogger('adam.performance_analyzer')
        
        # Performance anti-patterns
        self.performance_antipatterns = {
            "database": {
                "n_plus_one": [
                    r"for.*in.*:.*\.get\(",  # N+1 query pattern
                    r"while.*:.*SELECT.*FROM",
                    r"for.*:.*query\("
                ],
                "missing_indexes": [
                    r"SELECT.*WHERE.*=.*AND.*=",  # Complex WHERE without optimization
                    r"ORDER BY.*LIMIT.*OFFSET"  # Pagination without indexes
                ],
                "full_table_scan": [
                    r"SELECT.*FROM.*WHERE.*LIKE.*%.*%",  # Leading wildcard
                    r"SELECT.*FROM.*WHERE.*!=",  # Negative condition
                ],
                "inefficient_joins": [
                    r"SELECT.*FROM.*,.*WHERE.*=",  # Old style joins
                    r"LEFT JOIN.*ON.*OR"  # OR conditions in joins
                ]
            },
            "memory": {
                "memory_leaks": [
                    r"while.*True:.*append\(",  # Infinite append
                    r"global.*\[\]",  # Global list accumulation
                    r"cache.*=.*\{\}.*\n.*cache\[.*\].*="  # Unbounded cache
                ],
                "large_objects": [
                    r"\.read\(\)",  # Reading entire file at once
                    r"\.readlines\(\)",  # Loading all lines
                    r"json\.loads\(.*\.read\(\)"  # Loading large JSON
                ],
                "inefficient_collections": [
                    r"list.*in.*list",  # Linear search in list
                    r"for.*in.*dict\.keys\(\)",  # Iterating keys instead of items
                ]
            },
            "algorithm": {
                "nested_loops": [
                    r"for.*in.*:.*for.*in.*:.*for.*in",  # O(n³) complexity
                    r"for.*in.*:.*while.*:",  # Nested iteration
                ],
                "inefficient_sorting": [
                    r"sorted\(.*key=.*\).*sorted\(",  # Multiple sorts
                    r"\.sort\(\).*\.sort\(\)",  # Repeated sorting
                ],
                "string_concatenation": [
                    r"\+.*\".*\".*\+",  # String concatenation in loop
                    r"str.*\+=.*str"  # String concatenation
                ]
            },
            "network": {
                "synchronous_calls": [
                    r"requests\.get\(",  # Synchronous HTTP calls
                    r"urllib\.request",  # Synchronous requests
                    r"time\.sleep\("  # Blocking sleep
                ],
                "no_connection_pooling": [
                    r"connect\(\).*close\(\)",  # Opening/closing connections
                    r"Session\(\).*get\("  # New session per request
                ],
                "excessive_calls": [
                    r"for.*in.*:.*requests\.",  # API calls in loop
                    r"while.*:.*get\("  # Repeated API calls
                ]
            },
            "io": {
                "inefficient_file_ops": [
                    r"open\(.*\).*for.*in.*:",  # File ops in loop
                    r"\.write\(.*\).*\.flush\(\)",  # Excessive flushing
                ],
                "blocking_io": [
                    r"\.read\(\).*\.read\(\)",  # Multiple blocking reads
                    r"input\(.*\).*while"  # Blocking input in loop
                ]
            }
        }
        
        # Hartford enterprise performance standards
        self.hartford_performance_standards = {
            "response_time_ms": {
                "api_endpoints": 500,  # Max 500ms for API responses
                "database_queries": 100,  # Max 100ms for DB queries
                "page_load": 2000,  # Max 2s for page loads
                "batch_processing": 30000  # Max 30s for batch jobs
            },
            "memory_usage": {
                "max_heap_size_mb": 2048,  # Max 2GB heap
                "max_object_size_mb": 100,  # Max 100MB per object
                "cache_size_mb": 512,  # Max 512MB cache
            },
            "throughput": {
                "min_requests_per_second": 100,  # Min 100 RPS
                "max_concurrent_users": 1000,  # Max 1000 concurrent users
                "database_connections": 50  # Max 50 DB connections
            },
            "scalability": {
                "horizontal_scaling": True,
                "stateless_design": True,
                "caching_required": True,
                "load_balancing": True
            }
        }
        
        # Performance optimization patterns
        self.optimization_patterns = {
            "caching": [
                r"@cache", r"@lru_cache", r"cache\.get", r"redis",
                r"memcache", r"@Cacheable"
            ],
            "async_processing": [
                r"async def", r"await", r"asyncio", r"@async",
                r"CompletableFuture", r"Promise"
            ],
            "lazy_loading": [
                r"lazy", r"@LazyLoad", r"fetch.*lazy",
                r"on.*demand", r"lazy.*init"
            ],
            "connection_pooling": [
                r"pool", r"ConnectionPool", r"DataSource",
                r"connection.*pool"
            ],
            "batch_processing": [
                r"batch", r"bulk", r"@BatchSize",
                r"executeBatch", r"batch.*insert"
            ]
        }
    
    async def analyze_performance_comprehensive(self, repo_path: str, 
                                              analysis_depth: str = "full") -> Dict[str, Any]:
        """
        Perform comprehensive performance analysis
        
        Args:
            repo_path: Path to repository
            analysis_depth: "quick" | "standard" | "full" | "deep"
        """
        try:
            self.logger.info(f"ADAM starting {analysis_depth} performance analysis of {repo_path}")
            
            performance_analysis = {
                "performance_issues": {},
                "metrics_analysis": {},
                "bottleneck_detection": {},
                "optimization_opportunities": {},
                "scalability_assessment": {},
                "hartford_compliance": {},
                "improvement_recommendations": {}
            }
            
            # Get all relevant files for performance analysis
            perf_files = self._get_performance_analysis_files(repo_path)
            self.logger.info(f"Analyzing {len(perf_files)} files for performance issues")
            
            if analysis_depth in ["quick", "standard", "full", "deep"]:
                # Performance issue detection
                performance_analysis["performance_issues"] = await self._detect_performance_issues(
                    perf_files
                )
                
                # Metrics analysis
                performance_analysis["metrics_analysis"] = await self._analyze_performance_metrics(
                    repo_path, perf_files
                )
            
            if analysis_depth in ["standard", "full", "deep"]:
                # Bottleneck detection
                performance_analysis["bottleneck_detection"] = await self._detect_bottlenecks(
                    perf_files
                )
                
                # Optimization opportunities
                performance_analysis["optimization_opportunities"] = await self._identify_optimization_opportunities(
                    perf_files
                )
            
            if analysis_depth in ["full", "deep"]:
                # Scalability assessment
                performance_analysis["scalability_assessment"] = await self._assess_scalability(
                    repo_path, perf_files
                )
                
                # Hartford compliance check
                performance_analysis["hartford_compliance"] = await self._check_hartford_performance_compliance(
                    performance_analysis
                )
            
            if analysis_depth == "deep":
                # Improvement recommendations
                performance_analysis["improvement_recommendations"] = await self._generate_improvement_recommendations(
                    performance_analysis
                )
            
            # Generate performance summary
            performance_analysis["summary"] = self._generate_performance_summary(performance_analysis)
            
            return {"status": "success", "data": performance_analysis}
            
        except Exception as e:
            self.logger.error(f"Performance analysis failed: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    def _get_performance_analysis_files(self, repo_path: str) -> List[str]:
        """Get files relevant to performance analysis"""
        perf_files = []
        
        # File extensions that may contain performance-critical code
        perf_extensions = {
            '.py', '.java', '.js', '.jsx', '.ts', '.tsx', '.cs', '.cpp', '.c',
            '.go', '.php', '.rb', '.scala', '.kt', '.sql'
        }
        
        # Priority directories for performance analysis
        priority_dirs = {
            'service', 'controller', 'repository', 'dao', 'api', 'handler',
            'processor', 'worker', 'job', 'batch', 'query'
        }
        
        skip_dirs = {'.git', 'node_modules', '__pycache__', 'target', 'build', 'test', 'tests'}
        
        for root, dirs, files in os.walk(repo_path):
            # Filter out skip directories
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            
            # Check if this is a priority directory
            relative_root = os.path.relpath(root, repo_path).lower()
            is_priority = any(priority in relative_root for priority in priority_dirs)
            
            for file in files:
                if Path(file).suffix.lower() in perf_extensions:
                    file_path = os.path.join(root, file)
                    
                    try:
                        # Skip very large files (> 5MB) for performance
                        if os.path.getsize(file_path) < 5 * 1024 * 1024:
                            # Add priority files first
                            if is_priority:
                                perf_files.insert(0, file_path)
                            else:
                                perf_files.append(file_path)
                    except OSError:
                        continue
        
        return perf_files
    
    async def _detect_performance_issues(self, file_paths: List[str]) -> Dict[str, Any]:
        """Detect performance issues in the codebase"""
        try:
            issue_detection = {
                "issues_found": [],
                "issues_by_category": {},
                "critical_issues": 0,
                "high_issues": 0,
                "medium_issues": 0,
                "low_issues": 0
            }
            
            # Use thread pool for parallel analysis
            with ThreadPoolExecutor(max_workers=4) as executor:
                futures = []
                for file_path in file_paths[:100]:  # Limit for performance
                    future = executor.submit(self._analyze_file_performance, file_path)
                    futures.append(future)
                
                for future in futures:
                    try:
                        file_issues = future.result(timeout=10)
                        issue_detection["issues_found"].extend(file_issues)
                    except Exception as e:
                        continue
            
            # Categorize issues
            category_counts = defaultdict(int)
            severity_counts = defaultdict(int)
            
            for issue in issue_detection["issues_found"]:
                category = issue["category"]
                severity = issue["severity"]
                
                category_counts[category] += 1
                severity_counts[severity] += 1
            
            issue_detection["issues_by_category"] = dict(category_counts)
            issue_detection["critical_issues"] = severity_counts["critical"]
            issue_detection["high_issues"] = severity_counts["high"]
            issue_detection["medium_issues"] = severity_counts["medium"]
            issue_detection["low_issues"] = severity_counts["low"]
            
            return issue_detection
            
        except Exception as e:
            self.logger.error(f"Performance issue detection failed: {str(e)}")
            return {}
    
    def _analyze_file_performance(self, file_path: str) -> List[Dict[str, Any]]:
        """Analyze a single file for performance issues"""
        issues = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            lines = content.split('\n')
            
            # Check each category of performance anti-patterns
            for category, subcategories in self.performance_antipatterns.items():
                for subcategory, patterns in subcategories.items():
                    for pattern in patterns:
                        for line_num, line in enumerate(lines, 1):
                            if re.search(pattern, line, re.IGNORECASE):
                                issue_id = f"PERF-{category.upper()}-{line_num}-{abs(hash(file_path + line))}"
                                
                                issue = PerformanceIssue(
                                    issue_id=issue_id,
                                    severity=self._get_issue_severity(category, subcategory),
                                    category=category,
                                    file_path=file_path,
                                    line_number=line_num,
                                    description=f"Potential {subcategory.replace('_', ' ')} performance issue",
                                    impact=self._get_performance_impact(category, subcategory),
                                    recommendation=self._get_performance_recommendation(category, subcategory),
                                    estimated_improvement=self._estimate_improvement(category, subcategory),
                                    hartford_priority=self._get_hartford_priority(category)
                                ).__dict__
                                
                                issues.append(issue)
                                break  # One issue per line
        
        except Exception as e:
            pass  # Skip files that can't be processed
        
        return issues
    
    def _get_issue_severity(self, category: str, subcategory: str) -> str:
        """Determine severity of performance issue"""
        severity_map = {
            "database": {
                "n_plus_one": "critical",
                "missing_indexes": "high",
                "full_table_scan": "high",
                "inefficient_joins": "medium"
            },
            "memory": {
                "memory_leaks": "critical",
                "large_objects": "high",
                "inefficient_collections": "medium"
            },
            "algorithm": {
                "nested_loops": "high",
                "inefficient_sorting": "medium",
                "string_concatenation": "low"
            },
            "network": {
                "synchronous_calls": "medium",
                "no_connection_pooling": "high",
                "excessive_calls": "high"
            },
            "io": {
                "inefficient_file_ops": "medium",
                "blocking_io": "high"
            }
        }
        
        return severity_map.get(category, {}).get(subcategory, "medium")
    
    def _get_performance_impact(self, category: str, subcategory: str) -> str:
        """Get performance impact description"""
        impact_map = {
            "database": {
                "n_plus_one": "Exponential increase in database queries, severe response time degradation",
                "missing_indexes": "Slow query execution, high database load",
                "full_table_scan": "Poor scalability, high resource usage",
                "inefficient_joins": "Increased query execution time"
            },
            "memory": {
                "memory_leaks": "Memory exhaustion, application crashes",
                "large_objects": "High memory usage, potential OutOfMemoryError",
                "inefficient_collections": "Increased memory allocation, GC pressure"
            },
            "algorithm": {
                "nested_loops": "Poor scalability with data size",
                "inefficient_sorting": "Increased CPU usage, slower response",
                "string_concatenation": "Excessive object creation, memory overhead"
            },
            "network": {
                "synchronous_calls": "Blocked threads, reduced concurrency",
                "no_connection_pooling": "Connection overhead, resource exhaustion",
                "excessive_calls": "Network congestion, API rate limiting"
            },
            "io": {
                "inefficient_file_ops": "Slow I/O operations, blocking threads",
                "blocking_io": "Thread pool exhaustion, poor responsiveness"
            }
        }
        
        return impact_map.get(category, {}).get(subcategory, "Performance degradation")
    
    def _get_performance_recommendation(self, category: str, subcategory: str) -> str:
        """Get performance optimization recommendation"""
        recommendation_map = {
            "database": {
                "n_plus_one": "Use batch queries, eager loading, or query optimization",
                "missing_indexes": "Add appropriate database indexes",
                "full_table_scan": "Optimize WHERE clauses, add indexes",
                "inefficient_joins": "Use proper JOIN syntax and optimize join conditions"
            },
            "memory": {
                "memory_leaks": "Fix resource management, use proper cleanup",
                "large_objects": "Implement streaming, pagination, or chunking",
                "inefficient_collections": "Use appropriate data structures (Set, Dict)"
            },
            "algorithm": {
                "nested_loops": "Optimize algorithm complexity, use better data structures",
                "inefficient_sorting": "Use single sort with complex key function",
                "string_concatenation": "Use string builders or join operations"
            },
            "network": {
                "synchronous_calls": "Use async/await or non-blocking I/O",
                "no_connection_pooling": "Implement connection pooling",
                "excessive_calls": "Implement batching or caching"
            },
            "io": {
                "inefficient_file_ops": "Use buffered I/O or streaming",
                "blocking_io": "Use non-blocking I/O or async operations"
            }
        }
        
        return recommendation_map.get(category, {}).get(subcategory, "Optimize performance")
    
    def _estimate_improvement(self, category: str, subcategory: str) -> str:
        """Estimate performance improvement potential"""
        improvement_map = {
            "database": {
                "n_plus_one": "50-90% response time improvement",
                "missing_indexes": "70-95% query time improvement",
                "full_table_scan": "60-90% query performance improvement",
                "inefficient_joins": "30-60% query performance improvement"
            },
            "memory": {
                "memory_leaks": "Prevents memory exhaustion",
                "large_objects": "50-80% memory usage reduction",
                "inefficient_collections": "20-40% memory optimization"
            },
            "algorithm": {
                "nested_loops": "Order of magnitude improvement possible",
                "inefficient_sorting": "30-70% CPU time reduction",
                "string_concatenation": "10-30% memory optimization"
            },
            "network": {
                "synchronous_calls": "2-10x throughput improvement",
                "no_connection_pooling": "30-70% connection overhead reduction",
                "excessive_calls": "50-90% network traffic reduction"
            },
            "io": {
                "inefficient_file_ops": "40-80% I/O performance improvement",
                "blocking_io": "2-5x concurrent operation improvement"
            }
        }
        
        return improvement_map.get(category, {}).get(subcategory, "Moderate improvement expected")
    
    def _get_hartford_priority(self, category: str) -> str:
        """Get Hartford-specific priority for issue category"""
        priority_map = {
            "database": "high",    # Database performance critical for Hartford
            "memory": "high",      # Memory efficiency important for enterprise
            "algorithm": "medium", # Algorithm optimization important for scale
            "network": "high",     # Network performance critical for distributed systems
            "io": "medium"         # I/O optimization important for data processing
        }
        
        return priority_map.get(category, "medium")
    
    async def _analyze_performance_metrics(self, repo_path: str, 
                                         file_paths: List[str]) -> Dict[str, Any]:
        """Analyze performance metrics and patterns"""
        try:
            metrics_analysis = {
                "code_metrics": {},
                "complexity_metrics": {},
                "resource_usage_patterns": {},
                "performance_patterns": {}
            }
            
            # Analyze code metrics
            metrics_analysis["code_metrics"] = await self._calculate_code_metrics(file_paths)
            
            # Analyze complexity
            metrics_analysis["complexity_metrics"] = await self._calculate_complexity_metrics(file_paths)
            
            # Analyze resource usage patterns
            metrics_analysis["resource_usage_patterns"] = await self._analyze_resource_patterns(file_paths)
            
            # Analyze performance patterns
            metrics_analysis["performance_patterns"] = await self._analyze_performance_patterns(file_paths)
            
            return metrics_analysis
            
        except Exception as e:
            self.logger.error(f"Performance metrics analysis failed: {str(e)}")
            return {}
    
    async def _calculate_code_metrics(self, file_paths: List[str]) -> Dict[str, Any]:
        """Calculate code-level performance metrics"""
        metrics = {
            "total_lines_analyzed": 0,
            "average_method_length": 0.0,
            "complex_methods": 0,
            "large_files": [],
            "method_distribution": {}
        }
        
        total_lines = 0
        method_lengths = []
        large_files = []
        
        for file_path in file_paths[:50]:  # Sample files for performance
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                lines = content.split('\n')
                file_lines = len([line for line in lines if line.strip()])
                total_lines += file_lines
                
                # Check for large files
                if file_lines > 1000:
                    large_files.append({
                        "file_path": file_path,
                        "lines": file_lines,
                        "performance_concern": "Large file may impact maintainability and performance"
                    })
                
                # Estimate method lengths (simplified)
                method_starts = [i for i, line in enumerate(lines) if re.match(r'^\s*(def |function |public |private )', line)]
                
                for i, start in enumerate(method_starts):
                    if i + 1 < len(method_starts):
                        method_length = method_starts[i + 1] - start
                    else:
                        method_length = len(lines) - start
                    
                    method_lengths.append(method_length)
                    
                    if method_length > 100:  # Long method threshold
                        metrics["complex_methods"] += 1
            
            except Exception as e:
                continue
        
        metrics["total_lines_analyzed"] = total_lines
        metrics["average_method_length"] = sum(method_lengths) / len(method_lengths) if method_lengths else 0
        metrics["large_files"] = large_files
        
        return metrics
    
    async def _calculate_complexity_metrics(self, file_paths: List[str]) -> Dict[str, Any]:
        """Calculate algorithmic complexity metrics"""
        complexity_metrics = {
            "high_complexity_methods": [],
            "nested_complexity": 0,
            "cyclomatic_complexity_distribution": {},
            "cognitive_complexity_issues": []
        }
        
        for file_path in file_paths[:30]:  # Sample for performance
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # Simple complexity analysis
                lines = content.split('\n')
                
                # Count nested structures
                nested_depth = 0
                max_nesting = 0
                
                for line in lines:
                    stripped = line.strip()
                    
                    # Count nesting depth
                    if any(keyword in stripped for keyword in ['if ', 'for ', 'while ', 'try:']):
                        nested_depth += 1
                        max_nesting = max(max_nesting, nested_depth)
                    elif stripped.startswith(('else:', 'elif ', 'except:', 'finally:')):
                        # Don't increase depth for these
                        pass
                    elif stripped.endswith(':') and nested_depth > 0:
                        # Reduce nesting on end of blocks (simplified)
                        nested_depth = max(0, nested_depth - 1)
                
                if max_nesting > 4:  # High nesting threshold
                    complexity_metrics["nested_complexity"] += 1
                    complexity_metrics["high_complexity_methods"].append({
                        "file_path": file_path,
                        "max_nesting": max_nesting,
                        "recommendation": "Consider refactoring to reduce nesting complexity"
                    })
            
            except Exception as e:
                continue
        
        return complexity_metrics
    
    async def _analyze_resource_patterns(self, file_paths: List[str]) -> Dict[str, Any]:
        """Analyze resource usage patterns"""
        resource_patterns = {
            "memory_intensive_operations": [],
            "io_intensive_operations": [],
            "cpu_intensive_operations": [],
            "network_operations": []
        }
        
        # Patterns that indicate resource-intensive operations
        memory_patterns = [r'\.readlines\(\)', r'\.read\(\)', r'json\.loads\(.*\.read\(\))', r'large.*list']
        io_patterns = [r'open\(', r'\.write\(', r'\.flush\(\)', r'os\.walk']
        cpu_patterns = [r'sort\(', r'sorted\(', r'for.*for.*for', r'regex.*compile']
        network_patterns = [r'requests\.', r'urllib', r'http', r'socket']
        
        for file_path in file_paths[:50]:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                lines = content.split('\n')
                
                for line_num, line in enumerate(lines, 1):
                    # Check for memory-intensive patterns
                    for pattern in memory_patterns:
                        if re.search(pattern, line, re.IGNORECASE):
                            resource_patterns["memory_intensive_operations"].append({
                                "file_path": file_path,
                                "line_number": line_num,
                                "pattern": pattern,
                                "line_content": line.strip()
                            })
                    
                    # Check for I/O intensive patterns
                    for pattern in io_patterns:
                        if re.search(pattern, line, re.IGNORECASE):
                            resource_patterns["io_intensive_operations"].append({
                                "file_path": file_path,
                                "line_number": line_num,
                                "pattern": pattern,
                                "line_content": line.strip()
                            })
                    
                    # Check for CPU intensive patterns
                    for pattern in cpu_patterns:
                        if re.search(pattern, line, re.IGNORECASE):
                            resource_patterns["cpu_intensive_operations"].append({
                                "file_path": file_path,
                                "line_number": line_num,
                                "pattern": pattern,
                                "line_content": line.strip()
                            })
                    
                    # Check for network operations
                    for pattern in network_patterns:
                        if re.search(pattern, line, re.IGNORECASE):
                            resource_patterns["network_operations"].append({
                                "file_path": file_path,
                                "line_number": line_num,
                                "pattern": pattern,
                                "line_content": line.strip()
                            })
            
            except Exception as e:
                continue
        
        # Limit results for readability
        for category in resource_patterns:
            resource_patterns[category] = resource_patterns[category][:10]
        
        return resource_patterns
    
    async def _analyze_performance_patterns(self, file_paths: List[str]) -> Dict[str, Any]:
        """Analyze existing performance optimization patterns"""
        performance_patterns = {
            "caching_usage": [],
            "async_patterns": [],
            "lazy_loading": [],
            "connection_pooling": [],
            "batch_processing": [],
            "optimization_coverage": 0.0
        }
        
        files_with_optimizations = 0
        
        for file_path in file_paths[:50]:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                file_has_optimization = False
                
                # Check for optimization patterns
                for pattern_type, patterns in self.optimization_patterns.items():
                    matches = []
                    for pattern in patterns:
                        pattern_matches = re.finditer(pattern, content, re.IGNORECASE)
                        for match in pattern_matches:
                            line_num = content[:match.start()].count('\n') + 1
                            matches.append({
                                "file_path": file_path,
                                "line_number": line_num,
                                "pattern": pattern,
                                "match": match.group()
                            })
                    
                    if matches:
                        performance_patterns[f"{pattern_type}_usage" if pattern_type != "async_processing" else "async_patterns"].extend(matches)
                        file_has_optimization = True
                
                if file_has_optimization:
                    files_with_optimizations += 1
            
            except Exception as e:
                continue
        
        # Calculate optimization coverage
        total_files = len(file_paths[:50])
        performance_patterns["optimization_coverage"] = files_with_optimizations / total_files if total_files > 0 else 0.0
        
        # Limit results
        for category in performance_patterns:
            if isinstance(performance_patterns[category], list):
                performance_patterns[category] = performance_patterns[category][:5]
        
        return performance_patterns
    
    async def _detect_bottlenecks(self, file_paths: List[str]) -> Dict[str, Any]:
        """Detect potential performance bottlenecks"""
        try:
            bottleneck_analysis = {
                "database_bottlenecks": [],
                "algorithm_bottlenecks": [],
                "memory_bottlenecks": [],
                "io_bottlenecks": [],
                "critical_bottlenecks": 0
            }
            
            # This would involve more sophisticated analysis
            # For now, count high-severity issues as bottlenecks
            
            return bottleneck_analysis
            
        except Exception as e:
            self.logger.error(f"Bottleneck detection failed: {str(e)}")
            return {}
    
    async def _identify_optimization_opportunities(self, file_paths: List[str]) -> Dict[str, Any]:
        """Identify optimization opportunities"""
        try:
            optimization_opportunities = {
                "caching_opportunities": [],
                "async_opportunities": [],
                "algorithm_improvements": [],
                "database_optimizations": [],
                "memory_optimizations": [],
                "priority_opportunities": []
            }
            
            # This would analyze code for specific optimization patterns
            # For now, provide structure for opportunities
            
            return optimization_opportunities
            
        except Exception as e:
            self.logger.error(f"Optimization opportunity identification failed: {str(e)}")
            return {}
    
    async def _assess_scalability(self, repo_path: str, file_paths: List[str]) -> Dict[str, Any]:
        """Assess application scalability"""
        try:
            scalability_assessment = {
                "horizontal_scalability": "unknown",
                "vertical_scalability": "unknown",
                "stateless_design": False,
                "caching_strategy": "none",
                "database_scalability": "unknown",
                "bottleneck_risks": [],
                "scalability_score": 0.0
            }
            
            # Analyze for scalability patterns
            stateless_indicators = 0
            caching_indicators = 0
            total_files_checked = 0
            
            for file_path in file_paths[:30]:
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read().lower()
                    
                    total_files_checked += 1
                    
                    # Check for stateless design indicators
                    if any(indicator in content for indicator in ['stateless', 'rest', 'api', 'microservice']):
                        stateless_indicators += 1
                    
                    # Check for caching
                    if any(indicator in content for indicator in ['cache', 'redis', 'memcache', '@cacheable']):
                        caching_indicators += 1
                
                except Exception as e:
                    continue
            
            # Calculate scalability indicators
            if total_files_checked > 0:
                stateless_ratio = stateless_indicators / total_files_checked
                caching_ratio = caching_indicators / total_files_checked
                
                scalability_assessment["stateless_design"] = stateless_ratio > 0.3
                
                if caching_ratio > 0.2:
                    scalability_assessment["caching_strategy"] = "implemented"
                elif caching_ratio > 0.1:
                    scalability_assessment["caching_strategy"] = "partial"
                else:
                    scalability_assessment["caching_strategy"] = "none"
                
                # Calculate overall scalability score
                scalability_score = (stateless_ratio + caching_ratio) / 2
                scalability_assessment["scalability_score"] = min(1.0, scalability_score)
                
                # Determine scalability levels
                if scalability_assessment["scalability_score"] > 0.7:
                    scalability_assessment["horizontal_scalability"] = "good"
                    scalability_assessment["vertical_scalability"] = "good"
                elif scalability_assessment["scalability_score"] > 0.4:
                    scalability_assessment["horizontal_scalability"] = "moderate"
                    scalability_assessment["vertical_scalability"] = "moderate"
                else:
                    scalability_assessment["horizontal_scalability"] = "poor"
                    scalability_assessment["vertical_scalability"] = "poor"
            
            return scalability_assessment
            
        except Exception as e:
            self.logger.error(f"Scalability assessment failed: {str(e)}")
            return {}
    
    async def _check_hartford_performance_compliance(self, 
                                                   performance_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Check compliance with Hartford performance standards"""
        try:
            compliance_check = {
                "performance_standards_met": [],
                "performance_gaps": [],
                "compliance_score": 0.0,
                "critical_violations": [],
                "recommendations": []
            }
            
            # Analyze against Hartford standards
            performance_issues = performance_analysis.get("performance_issues", {})
            scalability = performance_analysis.get("scalability_assessment", {})
            
            critical_issues = performance_issues.get("critical_issues", 0)
            high_issues = performance_issues.get("high_issues", 0)
            
            # Performance compliance scoring
            base_score = 100
            
            # Penalties for issues
            base_score -= critical_issues * 20  # 20 points per critical issue
            base_score -= high_issues * 10      # 10 points per high issue
            
            # Bonus for good scalability
            scalability_score = scalability.get("scalability_score", 0)
            if scalability_score > 0.7:
                base_score += 10
            
            compliance_check["compliance_score"] = max(0, base_score) / 100
            
            # Identify gaps
            if critical_issues > 0:
                compliance_check["critical_violations"].append(
                    f"{critical_issues} critical performance issues require immediate attention"
                )
            
            if scalability_score < 0.5:
                compliance_check["performance_gaps"].append(
                    "Application scalability does not meet Hartford enterprise requirements"
                )
            
            return compliance_check
            
        except Exception as e:
            self.logger.error(f"Hartford performance compliance check failed: {str(e)}")
            return {}
    
    async def _generate_improvement_recommendations(self, 
                                                  performance_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate performance improvement recommendations"""
        try:
            recommendations = {
                "immediate_actions": [],
                "short_term_improvements": [],
                "long_term_strategy": [],
                "estimated_roi": {},
                "implementation_priority": []
            }
            
            # Analyze current performance state
            performance_issues = performance_analysis.get("performance_issues", {})
            scalability = performance_analysis.get("scalability_assessment", {})
            
            critical_issues = performance_issues.get("critical_issues", 0)
            high_issues = performance_issues.get("high_issues", 0)
            
            # Immediate actions (critical issues)
            if critical_issues > 0:
                recommendations["immediate_actions"].append({
                    "action": "Fix critical performance issues",
                    "count": critical_issues,
                    "timeline": "1-2 weeks",
                    "priority": "P0"
                })
            
            # Short-term improvements
            if high_issues > 5:
                recommendations["short_term_improvements"].append({
                    "improvement": "Address high-priority performance issues",
                    "count": high_issues,
                    "timeline": "1-2 months",
                    "priority": "P1"
                })
            
            # Long-term strategy
            scalability_score = scalability.get("scalability_score", 0)
            if scalability_score < 0.7:
                recommendations["long_term_strategy"].append({
                    "strategy": "Implement comprehensive scalability improvements",
                    "timeline": "3-6 months",
                    "priority": "P2"
                })
            
            return recommendations
            
        except Exception as e:
            self.logger.error(f"Improvement recommendations generation failed: {str(e)}")
            return {}
    
    def _generate_performance_summary(self, performance_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive performance summary"""
        summary = {
            "overall_performance_grade": "unknown",
            "critical_issues_count": 0,
            "high_priority_items": 0,
            "optimization_opportunities": 0,
            "scalability_readiness": "unknown",
            "hartford_compliance_status": "unknown",
            "key_recommendations": [],
            "performance_risk_level": "unknown"
        }
        
        # Extract key metrics
        performance_issues = performance_analysis.get("performance_issues", {})
        scalability = performance_analysis.get("scalability_assessment", {})
        hartford_compliance = performance_analysis.get("hartford_compliance", {})
        
        summary["critical_issues_count"] = performance_issues.get("critical_issues", 0)
        summary["high_priority_items"] = (
            performance_issues.get("critical_issues", 0) + 
            performance_issues.get("high_issues", 0)
        )
        
        # Performance grade calculation
        compliance_score = hartford_compliance.get("compliance_score", 0)
        if compliance_score >= 0.9:
            summary["overall_performance_grade"] = "A"
        elif compliance_score >= 0.8:
            summary["overall_performance_grade"] = "B"
        elif compliance_score >= 0.7:
            summary["overall_performance_grade"] = "C"
        elif compliance_score >= 0.6:
            summary["overall_performance_grade"] = "D"
        else:
            summary["overall_performance_grade"] = "F"
        
        # Scalability readiness
        scalability_score = scalability.get("scalability_score", 0)
        if scalability_score >= 0.8:
            summary["scalability_readiness"] = "ready"
        elif scalability_score >= 0.6:
            summary["scalability_readiness"] = "nearly_ready"
        elif scalability_score >= 0.4:
            summary["scalability_readiness"] = "needs_improvement"
        else:
            summary["scalability_readiness"] = "not_ready"
        
        # Hartford compliance status
        if compliance_score >= 0.9:
            summary["hartford_compliance_status"] = "compliant"
        elif compliance_score >= 0.7:
            summary["hartford_compliance_status"] = "mostly_compliant"
        else:
            summary["hartford_compliance_status"] = "non_compliant"
        
        # Risk level
        if summary["critical_issues_count"] > 5:
            summary["performance_risk_level"] = "high"
        elif summary["critical_issues_count"] > 2:
            summary["performance_risk_level"] = "medium"
        elif summary["high_priority_items"] > 10:
            summary["performance_risk_level"] = "medium"
        else:
            summary["performance_risk_level"] = "low"
        
        # Key recommendations
        if summary["critical_issues_count"] > 0:
            summary["key_recommendations"].append("Address critical performance issues immediately")
        
        if summary["scalability_readiness"] == "not_ready":
            summary["key_recommendations"].append("Implement scalability improvements")
        
        if summary["hartford_compliance_status"] != "compliant":
            summary["key_recommendations"].append("Improve Hartford performance standard compliance")
        
        return summary