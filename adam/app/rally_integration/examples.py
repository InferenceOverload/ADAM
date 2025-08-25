"""
ADAM Rally Integration Examples

Example usage of ADAM's Rally integration for Hartford Insurance
"""

import asyncio
import logging
from typing import Dict, Any

from . import get_adam_rally_integration
from .rally_models import RallyStatus

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def example_new_project_workflow():
    """
    Example: Create complete Rally structure for a NEW project
    
    This demonstrates how ADAM creates:
    - EPIC for overall project
    - Features for major functional areas
    - Stories for specific requirements  
    - Tasks for implementation steps
    """
    
    # Sample requirements analysis from ADAM's requirements processing
    requirements_analysis = {
        "project_overview": {
            "name": "Customer Portal API Enhancement",
            "type": "enhancement_project",
            "description": "Enhance customer portal with new API endpoints for better mobile experience",
            "category": "API Development",
            "business_value": "Improve customer mobile experience and increase API adoption"
        },
        "functional_requirements": [
            {
                "requirement": "Implement customer profile API endpoint",
                "category": "api_development",
                "description": "REST API endpoint to retrieve and update customer profile information",
                "acceptance_criteria": [
                    "GET /api/customer/profile returns customer data",
                    "PUT /api/customer/profile updates customer information",
                    "Proper error handling for invalid requests",
                    "Response time under 500ms"
                ],
                "story_points": 5
            },
            {
                "requirement": "Add mobile-optimized authentication",
                "category": "security",
                "description": "Implement mobile-friendly authentication flow",
                "acceptance_criteria": [
                    "Support OAuth 2.0 authentication",
                    "Token refresh mechanism works correctly",
                    "Multi-factor authentication support"
                ],
                "story_points": 8
            },
            {
                "requirement": "Create customer dashboard widgets API",
                "category": "api_development", 
                "description": "API endpoints for customizable dashboard widgets",
                "acceptance_criteria": [
                    "GET /api/dashboard/widgets returns available widgets",
                    "POST /api/dashboard/widgets/config saves widget configuration",
                    "Real-time updates via WebSocket"
                ],
                "story_points": 13
            }
        ]
    }
    
    try:
        # Get ADAM Rally integration instance
        # In production, this would use actual GCP project ID
        rally_integration = get_adam_rally_integration("hartford-adam-prod")
        
        # Create complete Rally project structure
        logger.info("ADAM creating new Rally project structure...")
        result = await rally_integration.create_new_project_structure(
            requirements_analysis,
            workflow_id="example_workflow_001"
        )
        
        if result.status == "success":
            logger.info("✅ Rally project structure created successfully!")
            
            # Print summary
            summary = result.data["project_summary"]
            logger.info(f"Created {summary['total_epics']} EPIC")
            logger.info(f"Created {summary['total_features']} Features")
            logger.info(f"Created {summary['total_stories']} Stories") 
            logger.info(f"Created {summary['total_tasks']} Tasks")
            
            # Print Rally URLs
            epic_url = result.data["rally_urls"]["epic_url"]
            logger.info(f"View EPIC in Rally: {epic_url}")
            
            return result.data
        else:
            logger.error(f"❌ Failed to create Rally structure: {result.message}")
            logger.error(f"Errors: {result.errors}")
            return None
            
    except Exception as e:
        logger.error(f"❌ Exception in Rally workflow: {str(e)}")
        return None


async def example_enhance_existing_project():
    """
    Example: Add new features to existing EPIC for enhancement projects
    """
    
    # New requirements to add to existing project
    enhancement_requirements = {
        "project_overview": {
            "name": "Mobile Push Notifications",
            "type": "enhancement_project", 
            "target_application": "Customer Portal API Enhancement"
        },
        "functional_requirements": [
            {
                "requirement": "Push notification API endpoints",
                "category": "api_development",
                "description": "APIs to send and manage push notifications to mobile apps",
                "acceptance_criteria": [
                    "POST /api/notifications/send sends notification",
                    "GET /api/notifications/history returns notification history",
                    "Support for iOS and Android platforms"
                ],
                "story_points": 8
            }
        ]
    }
    
    try:
        rally_integration = get_adam_rally_integration("hartford-adam-prod")
        
        # Enhance existing project (assuming EPIC US1234 exists)
        logger.info("ADAM enhancing existing Rally project...")
        result = await rally_integration.enhance_existing_project(
            enhancement_requirements,
            existing_epic_id="US1234",  # Existing EPIC FormattedID
            workflow_id="example_enhancement_001"
        )
        
        if result.status == "success":
            logger.info("✅ Rally project enhanced successfully!")
            
            summary = result.data["enhancement_summary"]
            logger.info(f"Enhanced EPIC: {summary['enhanced_epic_id']}")
            logger.info(f"Added {summary['new_features_added']} new Features")
            logger.info(f"Added {summary['new_stories_added']} new Stories")
            logger.info(f"Added {summary['new_tasks_added']} new Tasks")
            
            return result.data
        else:
            logger.error(f"❌ Failed to enhance Rally project: {result.message}")
            return None
            
    except Exception as e:
        logger.error(f"❌ Exception in Rally enhancement: {str(e)}")
        return None


async def example_update_story_status():
    """
    Example: Update Rally story status when ADAM completes work
    """
    
    try:
        rally_integration = get_adam_rally_integration("hartford-adam-prod")
        
        # Update story status to completed
        logger.info("ADAM updating Rally story status...")
        result = await rally_integration.update_story_status(
            story_id="US1236",  # Story FormattedID
            new_status=RallyStatus.COMPLETED,
            completion_notes="Implementation completed by ADAM Virtual Teammate. All acceptance criteria verified."
        )
        
        if result.status == "success":
            logger.info("✅ Rally story status updated successfully!")
            
            data = result.data
            logger.info(f"Story: {data['story_id']}")
            logger.info(f"Status changed: {data['old_status']} → {data['new_status']}")
            
            return result.data
        else:
            logger.error(f"❌ Failed to update story status: {result.message}")
            return None
            
    except Exception as e:
        logger.error(f"❌ Exception updating story status: {str(e)}")
        return None


async def example_link_github_pr():
    """
    Example: Link GitHub PR to Rally story
    """
    
    try:
        rally_integration = get_adam_rally_integration("hartford-adam-prod")
        
        # Link GitHub PR to Rally story
        logger.info("ADAM linking GitHub PR to Rally story...")
        result = await rally_integration.link_github_pr(
            story_id="US1236",  # Story FormattedID
            pr_url="https://github.com/hartford-insurance/customer-portal/pull/42",
            pr_title="Implement customer profile API endpoint - US1236"
        )
        
        if result.status == "success":
            logger.info("✅ GitHub PR linked to Rally story successfully!")
            
            data = result.data
            logger.info(f"Story: {data['story_id']}")
            logger.info(f"PR URL: {data['pr_url']}")
            logger.info(f"PR Title: {data['pr_title']}")
            
            return result.data
        else:
            logger.error(f"❌ Failed to link GitHub PR: {result.message}")
            return None
            
    except Exception as e:
        logger.error(f"❌ Exception linking GitHub PR: {str(e)}")
        return None


async def main():
    """
    Run all Rally integration examples
    """
    
    logger.info("🚀 ADAM Rally Integration Examples")
    logger.info("=" * 50)
    
    # Example 1: Create new project structure
    logger.info("\n📋 Example 1: Create New Project Structure")
    logger.info("-" * 40)
    project_result = await example_new_project_workflow()
    
    if project_result:
        # Example 2: Enhance existing project  
        logger.info("\n⚡ Example 2: Enhance Existing Project")
        logger.info("-" * 40)
        enhancement_result = await example_enhance_existing_project()
        
        # Example 3: Update story status
        logger.info("\n✅ Example 3: Update Story Status") 
        logger.info("-" * 40)
        status_result = await example_update_story_status()
        
        # Example 4: Link GitHub PR
        logger.info("\n🔗 Example 4: Link GitHub PR")
        logger.info("-" * 40)
        pr_result = await example_link_github_pr()
        
        logger.info("\n🎉 All examples completed!")
    else:
        logger.error("\n❌ Skipping remaining examples due to initial failure")


if __name__ == "__main__":
    """
    Run examples (Note: This requires proper GCP configuration and Rally credentials)
    
    To run:
    python -m app.rally_integration.examples
    """
    
    logger.info("Note: These examples require proper GCP Secret Manager configuration")
    logger.info("and valid Rally credentials for Hartford Insurance.")
    logger.info("In development/testing, use mock configurations.\n")
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("\n👋 Examples interrupted by user")
    except Exception as e:
        logger.error(f"\n💥 Examples failed with error: {str(e)}")