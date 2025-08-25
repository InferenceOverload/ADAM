"""
ADAM Core Workflow Engine Demonstration

Shows how to use ADAM's core workflow engine for Hartford Insurance development workflows
"""

import asyncio
import logging
from typing import Dict, Any
from datetime import datetime

from .adam_orchestrator import ADAMOrchestrator
from .models import Priority, SecurityLevel, HartfordContext, WorkflowRequest

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

async def demo_new_project_workflow():
    """Demonstrate NEW project workflow"""
    
    print("\n" + "="*80)
    print("ADAM CORE WORKFLOW ENGINE - NEW PROJECT DEMO")
    print("Hartford Insurance Virtual Teammate System")
    print("="*80)
    
    # Initialize ADAM Orchestrator
    gcp_project_id = "adam-hartford-demo"
    adam = ADAMOrchestrator(gcp_project_id)
    
    try:
        # Example: New microservice for Hartford Insurance claims processing
        requirements = """
        Create a new microservice for Hartford Insurance claims processing system.
        
        Requirements:
        - REST API for claim submission and processing
        - Integration with existing Hartford policy database
        - Real-time claim validation and fraud detection
        - Secure authentication with Hartford SSO
        - Compliance with PCI DSS and SOX requirements
        - Automated testing with 90% code coverage
        - Deployment to Hartford's GCP environment
        - Audit logging for all claim transactions
        - Performance requirements: < 2 second response time
        - High availability with 99.9% uptime
        
        Technology preferences:
        - Python/FastAPI for API development
        - PostgreSQL for data persistence
        - Redis for caching
        - Docker containerization
        - Kubernetes orchestration
        """
        
        print(f"\n📋 PROCESSING REQUIREMENTS:")
        print("-" * 50)
        print(requirements[:200] + "..." if len(requirements) > 200 else requirements)
        
        # Process request through ADAM
        print(f"\n🚀 STARTING ADAM WORKFLOW...")
        print("-" * 50)
        
        response = await adam.process_request(
            requirements=requirements,
            user_id="john.developer@hartford.com",
            priority=Priority.HIGH,
            security_level=SecurityLevel.INTERNAL,
            department="Claims Technology"
        )
        
        print(f"\n✅ WORKFLOW RESPONSE:")
        print("-" * 50)
        print(f"Workflow ID: {response.workflow_id}")
        print(f"Status: {response.status}")
        print(f"Message: {response.message}")
        print(f"Progress: {response.progress_percentage}%")
        print(f"Current Phase: {response.current_phase}")
        print(f"Next Phase: {response.next_phase}")
        
        if response.errors:
            print(f"\n⚠️ Errors: {response.errors}")
        
        if response.warnings:
            print(f"\n⚠️ Warnings: {response.warnings}")
        
        # Show artifacts created
        print(f"\n📦 ARTIFACTS CREATED:")
        print("-" * 50)
        for artifact_name, artifact_data in response.data.items():
            if isinstance(artifact_data, dict):
                print(f"• {artifact_name}: {len(artifact_data)} items")
            else:
                print(f"• {artifact_name}: {str(artifact_data)[:100]}...")
        
        # Show Hartford compliance checks
        print(f"\n🛡️ HARTFORD COMPLIANCE:")
        print("-" * 50)
        for check_name, result in response.compliance_checks.items():
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"• {check_name}: {status}")
        
        # Show security validations
        print(f"\n🔒 SECURITY VALIDATIONS:")
        print("-" * 50)
        for validation_name, result in response.security_validations.items():
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"• {validation_name}: {status}")
        
        # Get system status
        print(f"\n📊 SYSTEM STATUS:")
        print("-" * 50)
        system_status = await adam.get_system_status()
        print(f"Status: {system_status.status}")
        print(f"Active Workflows: {system_status.active_workflows}")
        print(f"Total Requests: {system_status.total_requests_processed}")
        print(f"Uptime: {system_status.uptime_seconds} seconds")
        print(f"Error Count (last hour): {system_status.error_count_last_hour}")
        
        # Show performance metrics
        print(f"\n⚡ PERFORMANCE METRICS:")
        print("-" * 50)
        for metric_name, value in system_status.performance_metrics.items():
            print(f"• {metric_name}: {value}")
        
        return response.workflow_id
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        return None
        
    finally:
        # Cleanup
        await adam.shutdown()

async def demo_enhancement_project_workflow():
    """Demonstrate ENHANCEMENT project workflow"""
    
    print("\n" + "="*80)
    print("ADAM CORE WORKFLOW ENGINE - ENHANCEMENT PROJECT DEMO")
    print("Hartford Insurance Virtual Teammate System")
    print("="*80)
    
    # Initialize ADAM Orchestrator
    gcp_project_id = "adam-hartford-demo"
    adam = ADAMOrchestrator(gcp_project_id)
    
    try:
        # Example: Enhancement to existing customer portal
        requirements = """
        Enhance the existing Hartford customer portal with new features.
        
        Enhancement Requirements:
        - Add mobile-responsive design for better user experience
        - Implement real-time policy status updates
        - Add chatbot integration for customer support
        - Enhance security with two-factor authentication
        - Improve page load performance by 50%
        - Add accessibility features for ADA compliance
        - Integrate with new Hartford mobile app APIs
        - Add advanced search and filtering capabilities
        - Implement user analytics and tracking
        
        Existing Repository:
        - GitHub: https://github.hartford.com/customer-portal/web-app
        - Technology: React/TypeScript frontend, Node.js backend
        - Database: MongoDB
        - Deployment: AWS ECS containers
        """
        
        print(f"\n📋 PROCESSING ENHANCEMENT REQUIREMENTS:")
        print("-" * 50)
        print(requirements[:200] + "..." if len(requirements) > 200 else requirements)
        
        # Process enhancement request through ADAM
        print(f"\n🚀 STARTING ADAM ENHANCEMENT WORKFLOW...")
        print("-" * 50)
        
        response = await adam.process_request(
            requirements=requirements,
            user_id="sarah.architect@hartford.com",
            priority=Priority.MEDIUM,
            security_level=SecurityLevel.INTERNAL,
            repository_url="https://github.hartford.com/customer-portal/web-app",
            department="Customer Experience Technology"
        )
        
        print(f"\n✅ ENHANCEMENT WORKFLOW RESPONSE:")
        print("-" * 50)
        print(f"Workflow ID: {response.workflow_id}")
        print(f"Status: {response.status}")
        print(f"Message: {response.message}")
        print(f"Progress: {response.progress_percentage}%")
        print(f"Current Phase: {response.current_phase}")
        
        # Show GitHub analysis results
        if "github_analysis" in response.data:
            github_data = response.data["github_analysis"]
            print(f"\n🔍 GITHUB ANALYSIS RESULTS:")
            print("-" * 50)
            print(f"Files Analyzed: {github_data.get('files_analyzed', 'N/A')}")
            print(f"Integration Points: {github_data.get('integration_points_found', 'N/A')}")
            print(f"Code Quality Score: {github_data.get('code_quality_score', 'N/A')}/10")
            print(f"Test Coverage: {github_data.get('test_coverage', 'N/A')}%")
            print(f"Security Issues: {github_data.get('security_issues', 'N/A')}")
        
        # Show Rally setup for enhancements
        if "rally_setup" in response.data:
            rally_data = response.data["rally_setup"]
            print(f"\n📋 RALLY PROJECT UPDATES:")
            print("-" * 50)
            print(f"Features Created: {rally_data.get('features_created', 'N/A')}")
            print(f"Stories Created: {rally_data.get('stories_created', 'N/A')}")
            print(f"Tasks Created: {rally_data.get('tasks_created', 'N/A')}")
        
        return response.workflow_id
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        return None
        
    finally:
        # Cleanup
        await adam.shutdown()

async def demo_workflow_monitoring():
    """Demonstrate workflow monitoring and status tracking"""
    
    print("\n" + "="*80)
    print("ADAM CORE WORKFLOW ENGINE - MONITORING DEMO")
    print("Hartford Insurance Virtual Teammate System")
    print("="*80)
    
    # Initialize ADAM Orchestrator
    gcp_project_id = "adam-hartford-demo"
    adam = ADAMOrchestrator(gcp_project_id)
    
    try:
        # Start a workflow
        requirements = "Create a simple REST API for Hartford customer data lookup with security compliance."
        
        print(f"\n🚀 STARTING MONITORED WORKFLOW...")
        print("-" * 50)
        
        response = await adam.process_request(
            requirements=requirements,
            user_id="monitor.user@hartford.com",
            priority=Priority.LOW,
            security_level=SecurityLevel.INTERNAL,
            department="API Development"
        )
        
        workflow_id = response.workflow_id
        print(f"Started Workflow: {workflow_id}")
        
        # Monitor workflow progress
        print(f"\n📊 MONITORING WORKFLOW PROGRESS...")
        print("-" * 50)
        
        for i in range(3):
            await asyncio.sleep(1)  # Simulate time passing
            
            status = await adam.get_workflow_status(workflow_id, "monitor.user@hartford.com")
            if status:
                print(f"Check {i+1}: {status.current_phase} ({status.progress_percentage}%)")
            else:
                print(f"Check {i+1}: Workflow not found or access denied")
        
        # Get user workflows
        print(f"\n👤 USER WORKFLOW HISTORY:")
        print("-" * 50)
        
        user_workflows = await adam.get_user_workflows("monitor.user@hartford.com")
        for wf in user_workflows[:3]:  # Show last 3
            print(f"• {wf['workflow_id']}: {wf['status']} ({wf['workflow_type']})")
        
        # Get analytics
        print(f"\n📈 SYSTEM ANALYTICS:")
        print("-" * 50)
        
        analytics = adam.get_analytics(days=7)
        print(f"Total Requests (7 days): {analytics.get('total_requests', 0)}")
        print(f"Success Rate: {analytics.get('success_rate', 0):.1%}")
        print(f"Avg Execution Time: {analytics.get('average_execution_time_minutes', 0):.1f} minutes")
        
        # Test capabilities
        print(f"\n🧪 CAPABILITY TESTING:")
        print("-" * 50)
        
        capability_tests = await adam.test_capabilities()
        for capability, result in capability_tests.items():
            status_icon = "✅" if result["status"] == "healthy" else "❌"
            print(f"{status_icon} {capability}: {result['message']}")
        
        return workflow_id
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        return None
        
    finally:
        # Cleanup
        await adam.shutdown()

async def main():
    """Main demo runner"""
    
    print("\n🤖 ADAM CORE WORKFLOW ENGINE DEMONSTRATION")
    print("Hartford Insurance AI Development Agent Manager")
    print("Version 1.0.0")
    print("\nThis demo shows ADAM's core workflow orchestration capabilities.")
    
    # Run demos
    demos = [
        ("New Project Workflow", demo_new_project_workflow),
        ("Enhancement Project Workflow", demo_enhancement_project_workflow),
        ("Workflow Monitoring", demo_workflow_monitoring)
    ]
    
    for demo_name, demo_func in demos:
        try:
            print(f"\n\n🎯 Running {demo_name}...")
            workflow_id = await demo_func()
            
            if workflow_id:
                print(f"\n✅ {demo_name} completed successfully!")
                print(f"   Workflow ID: {workflow_id}")
            else:
                print(f"\n⚠️ {demo_name} completed with issues")
                
        except Exception as e:
            print(f"\n❌ {demo_name} failed: {str(e)}")
        
        # Pause between demos
        await asyncio.sleep(2)
    
    print(f"\n\n🎉 ADAM CORE DEMO COMPLETED!")
    print("="*80)

if __name__ == "__main__":
    asyncio.run(main())