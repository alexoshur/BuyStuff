"""
Task automation framework for complex multi-step RPA processes
Provides predefined workflows and task templates for common automation scenarios
"""
import time
import logging
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum
from browser_automation import BrowserAutomation

logger = logging.getLogger(__name__)

class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"

@dataclass
class TaskResult:
    task_id: str
    status: TaskStatus
    message: str
    data: Dict[str, Any] = None
    error: str = None
    execution_time: float = 0.0

class TaskAutomation:
    """Advanced task automation framework for complex workflows"""
    
    def __init__(self, browser_automation: BrowserAutomation):
        self.browser = browser_automation
        self.task_results = []
        self.current_workflow = None
        self.workflow_variables = {}
        
    def execute_workflow(self, workflow: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a complete workflow with multiple tasks"""
        try:
            self.current_workflow = workflow
            workflow_name = workflow.get('name', 'Unknown Workflow')
            tasks = workflow.get('tasks', [])
            
            logger.info(f"Starting workflow: {workflow_name}")
            
            results = {
                'workflow_name': workflow_name,
                'total_tasks': len(tasks),
                'completed_tasks': 0,
                'failed_tasks': 0,
                'skipped_tasks': 0,
                'task_results': [],
                'workflow_variables': {},
                'total_execution_time': 0.0,
                'success': False
            }
            
            start_time = time.time()
            
            for i, task in enumerate(tasks):
                task_result = self._execute_single_task(task, i)
                results['task_results'].append(task_result)
                
                if task_result.status == TaskStatus.COMPLETED:
                    results['completed_tasks'] += 1
                elif task_result.status == TaskStatus.FAILED:
                    results['failed_tasks'] += 1
                elif task_result.status == TaskStatus.SKIPPED:
                    results['skipped_tasks'] += 1
                
                # Check if workflow should stop on failure
                if (task_result.status == TaskStatus.FAILED and 
                    workflow.get('stop_on_failure', True)):
                    logger.error(f"Workflow stopped due to task failure: {task_result.task_id}")
                    break
            
            results['total_execution_time'] = time.time() - start_time
            results['success'] = results['failed_tasks'] == 0
            results['workflow_variables'] = self.workflow_variables.copy()
            
            logger.info(f"Workflow completed: {workflow_name} - Success: {results['success']}")
            return results
            
        except Exception as e:
            logger.error(f"Workflow execution failed: {str(e)}")
            return {
                'workflow_name': workflow.get('name', 'Unknown'),
                'error': str(e),
                'success': False
            }
    
    def _execute_single_task(self, task: Dict[str, Any], task_index: int) -> TaskResult:
        """Execute a single task"""
        task_id = task.get('id', f'task_{task_index}')
        task_type = task.get('type', 'unknown')
        task_config = task.get('config', {})
        
        logger.info(f"Executing task {task_index + 1}: {task_id} ({task_type})")
        
        start_time = time.time()
        
        try:
            # Check if task should be skipped
            if self._should_skip_task(task):
                return TaskResult(
                    task_id=task_id,
                    status=TaskStatus.SKIPPED,
                    message="Task skipped due to condition",
                    execution_time=time.time() - start_time
                )
            
            # Execute task based on type
            result = self._execute_task_by_type(task_type, task_config)
            
            execution_time = time.time() - start_time
            
            if result['success']:
                # Store task result data in workflow variables
                if 'store_result_as' in task:
                    self.workflow_variables[task['store_result_as']] = result.get('data', {})
                
                return TaskResult(
                    task_id=task_id,
                    status=TaskStatus.COMPLETED,
                    message=result.get('message', 'Task completed successfully'),
                    data=result.get('data', {}),
                    execution_time=execution_time
                )
            else:
                return TaskResult(
                    task_id=task_id,
                    status=TaskStatus.FAILED,
                    message=result.get('message', 'Task failed'),
                    error=result.get('error', 'Unknown error'),
                    execution_time=execution_time
                )
                
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"Task {task_id} failed with exception: {str(e)}")
            return TaskResult(
                task_id=task_id,
                status=TaskStatus.FAILED,
                message=f"Task failed with exception: {str(e)}",
                error=str(e),
                execution_time=execution_time
            )
    
    def _should_skip_task(self, task: Dict[str, Any]) -> bool:
        """Check if task should be skipped based on conditions"""
        conditions = task.get('conditions', {})
        
        # Check if task depends on previous task success
        if 'depends_on' in conditions:
            depends_on = conditions['depends_on']
            for task_id in depends_on:
                # Find the task result
                task_result = None
                for result in self.task_results:
                    if result.task_id == task_id:
                        task_result = result
                        break
                
                if not task_result or task_result.status != TaskStatus.COMPLETED:
                    logger.info(f"Task skipped due to dependency: {task_id}")
                    return True
        
        # Check custom skip condition
        if 'skip_if' in conditions:
            skip_condition = conditions['skip_if']
            if self._evaluate_condition(skip_condition):
                logger.info(f"Task skipped due to condition: {skip_condition}")
                return True
        
        return False
    
    def _evaluate_condition(self, condition: str) -> bool:
        """Evaluate a condition string (simple implementation)"""
        try:
            # Replace variables with their values
            for var_name, var_value in self.workflow_variables.items():
                condition = condition.replace(f"${{{var_name}}}", str(var_value))
            
            # Simple evaluation (in production, use a proper expression evaluator)
            return eval(condition)
        except:
            return False
    
    def _execute_task_by_type(self, task_type: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute task based on its type"""
        try:
            if task_type == 'navigate':
                return self._task_navigate(config)
            elif task_type == 'click':
                return self._task_click(config)
            elif task_type == 'type':
                return self._task_type(config)
            elif task_type == 'wait':
                return self._task_wait(config)
            elif task_type == 'scroll':
                return self._task_scroll(config)
            elif task_type == 'hover':
                return self._task_hover(config)
            elif task_type == 'double_click':
                return self._task_double_click(config)
            elif task_type == 'right_click':
                return self._task_right_click(config)
            elif task_type == 'drag_drop':
                return self._task_drag_drop(config)
            elif task_type == 'select_dropdown':
                return self._task_select_dropdown(config)
            elif task_type == 'screenshot':
                return self._task_screenshot(config)
            elif task_type == 'extract_data':
                return self._task_extract_data(config)
            elif task_type == 'conditional':
                return self._task_conditional(config)
            elif task_type == 'loop':
                return self._task_loop(config)
            elif task_type == 'custom':
                return self._task_custom(config)
            else:
                return {
                    'success': False,
                    'message': f'Unknown task type: {task_type}',
                    'error': f'Task type {task_type} not supported'
                }
        except Exception as e:
            return {
                'success': False,
                'message': f'Task execution failed: {str(e)}',
                'error': str(e)
            }
    
    def _task_navigate(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Navigate to URL task"""
        url = config.get('url')
        if not url:
            return {'success': False, 'message': 'URL not provided', 'error': 'Missing URL'}
        
        # Replace variables in URL
        for var_name, var_value in self.workflow_variables.items():
            url = url.replace(f"${{{var_name}}}", str(var_value))
        
        success = self.browser.navigate_to_url(url)
        return {
            'success': success,
            'message': f'Navigated to {url}' if success else 'Failed to navigate',
            'data': {'url': url}
        }
    
    def _task_click(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Click element task"""
        element = config.get('element')
        method = config.get('method', 'selenium')
        timeout = config.get('timeout', 10)
        
        if not element:
            return {'success': False, 'message': 'Element not provided', 'error': 'Missing element'}
        
        success = self.browser.click_element_rpa(element, method, timeout)
        return {
            'success': success,
            'message': f'Clicked element: {element}' if success else 'Failed to click element',
            'data': {'element': element, 'method': method}
        }
    
    def _task_type(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Type text task"""
        element = config.get('element')
        text = config.get('text', '')
        clear_first = config.get('clear_first', True)
        method = config.get('method', 'selenium')
        
        if not element:
            return {'success': False, 'message': 'Element not provided', 'error': 'Missing element'}
        
        # Replace variables in text
        for var_name, var_value in self.workflow_variables.items():
            text = text.replace(f"${{{var_name}}}", str(var_value))
        
        success = self.browser.type_text_rpa(element, text, clear_first, method)
        return {
            'success': success,
            'message': f'Typed text: {text}' if success else 'Failed to type text',
            'data': {'element': element, 'text': text}
        }
    
    def _task_wait(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Wait for element task"""
        selector = config.get('selector')
        timeout = config.get('timeout', 10)
        condition = config.get('condition', 'presence')
        
        if not selector:
            return {'success': False, 'message': 'Selector not provided', 'error': 'Missing selector'}
        
        element = self.browser.wait_for_element_rpa(selector, timeout, condition)
        success = element is not None
        
        return {
            'success': success,
            'message': f'Element found: {selector}' if success else 'Element not found',
            'data': {'selector': selector, 'element_found': success}
        }
    
    def _task_scroll(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Scroll to element task"""
        element = config.get('element')
        
        if not element:
            return {'success': False, 'message': 'Element not provided', 'error': 'Missing element'}
        
        success = self.browser.scroll_to_element_rpa(element)
        return {
            'success': success,
            'message': f'Scrolled to element: {element}' if success else 'Failed to scroll to element',
            'data': {'element': element}
        }
    
    def _task_hover(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Hover over element task"""
        element = config.get('element')
        
        if not element:
            return {'success': False, 'message': 'Element not provided', 'error': 'Missing element'}
        
        success = self.browser.hover_element_rpa(element)
        return {
            'success': success,
            'message': f'Hovered over element: {element}' if success else 'Failed to hover over element',
            'data': {'element': element}
        }
    
    def _task_double_click(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Double click element task"""
        element = config.get('element')
        
        if not element:
            return {'success': False, 'message': 'Element not provided', 'error': 'Missing element'}
        
        success = self.browser.double_click_element_rpa(element)
        return {
            'success': success,
            'message': f'Double clicked element: {element}' if success else 'Failed to double click element',
            'data': {'element': element}
        }
    
    def _task_right_click(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Right click element task"""
        element = config.get('element')
        
        if not element:
            return {'success': False, 'message': 'Element not provided', 'error': 'Missing element'}
        
        success = self.browser.right_click_element_rpa(element)
        return {
            'success': success,
            'message': f'Right clicked element: {element}' if success else 'Failed to right click element',
            'data': {'element': element}
        }
    
    def _task_drag_drop(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Drag and drop task"""
        source = config.get('source')
        target = config.get('target')
        
        if not source or not target:
            return {'success': False, 'message': 'Source or target not provided', 'error': 'Missing source or target'}
        
        success = self.browser.drag_and_drop_rpa(source, target)
        return {
            'success': success,
            'message': f'Dragged from {source} to {target}' if success else 'Failed to drag and drop',
            'data': {'source': source, 'target': target}
        }
    
    def _task_select_dropdown(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Select dropdown option task"""
        dropdown = config.get('dropdown')
        option_text = config.get('option_text')
        option_value = config.get('option_value')
        option_index = config.get('option_index')
        
        if not dropdown:
            return {'success': False, 'message': 'Dropdown not provided', 'error': 'Missing dropdown'}
        
        success = self.browser.select_dropdown_option_rpa(
            dropdown, option_text, option_value, option_index
        )
        return {
            'success': success,
            'message': f'Selected dropdown option' if success else 'Failed to select dropdown option',
            'data': {
                'dropdown': dropdown,
                'option_text': option_text,
                'option_value': option_value,
                'option_index': option_index
            }
        }
    
    def _task_screenshot(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Take screenshot task"""
        filename = config.get('filename')
        
        screenshot_path = self.browser.save_screenshot_rpa(filename)
        success = screenshot_path is not None
        
        return {
            'success': success,
            'message': f'Screenshot saved: {screenshot_path}' if success else 'Failed to save screenshot',
            'data': {'screenshot_path': screenshot_path}
        }
    
    def _task_extract_data(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Extract data from page task"""
        selectors = config.get('selectors', {})
        extracted_data = {}
        
        try:
            for key, selector in selectors.items():
                element = self.browser.wait_for_element_rpa(selector, timeout=5)
                if element:
                    extracted_data[key] = element.text.strip()
                else:
                    extracted_data[key] = None
            
            return {
                'success': True,
                'message': f'Extracted data: {list(extracted_data.keys())}',
                'data': extracted_data
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Failed to extract data: {str(e)}',
                'error': str(e)
            }
    
    def _task_conditional(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Conditional task execution"""
        condition = config.get('condition')
        true_tasks = config.get('true_tasks', [])
        false_tasks = config.get('false_tasks', [])
        
        if self._evaluate_condition(condition):
            tasks_to_execute = true_tasks
        else:
            tasks_to_execute = false_tasks
        
        results = []
        for task in tasks_to_execute:
            result = self._execute_single_task(task, len(self.task_results))
            results.append(result)
        
        return {
            'success': True,
            'message': f'Executed {len(tasks_to_execute)} conditional tasks',
            'data': {'results': results}
        }
    
    def _task_loop(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Loop task execution"""
        loop_count = config.get('count', 1)
        tasks = config.get('tasks', [])
        
        results = []
        for i in range(loop_count):
            for task in tasks:
                # Add loop index to task config
                task_copy = task.copy()
                if 'config' not in task_copy:
                    task_copy['config'] = {}
                task_copy['config']['loop_index'] = i
                
                result = self._execute_single_task(task_copy, len(self.task_results))
                results.append(result)
        
        return {
            'success': True,
            'message': f'Executed loop {loop_count} times with {len(tasks)} tasks each',
            'data': {'results': results}
        }
    
    def _task_custom(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Custom task execution"""
        function_name = config.get('function')
        parameters = config.get('parameters', {})
        
        if not function_name:
            return {'success': False, 'message': 'Function name not provided', 'error': 'Missing function name'}
        
        # This would need to be implemented based on your specific needs
        # For now, return a placeholder
        return {
            'success': False,
            'message': 'Custom task execution not implemented',
            'error': 'Custom task execution requires implementation'
        }

# Predefined workflow templates
class WorkflowTemplates:
    """Predefined workflow templates for common automation scenarios"""
    
    @staticmethod
    def product_search_workflow(product_name: str, store_url: str) -> Dict[str, Any]:
        """Template for product search workflow"""
        return {
            'name': 'Product Search Workflow',
            'stop_on_failure': True,
            'tasks': [
                {
                    'id': 'navigate_to_store',
                    'type': 'navigate',
                    'config': {'url': store_url}
                },
                {
                    'id': 'wait_for_page_load',
                    'type': 'wait',
                    'config': {'selector': 'body', 'timeout': 10}
                },
                {
                    'id': 'find_search_box',
                    'type': 'wait',
                    'config': {'selector': 'input[type="search"], input[name="q"], input[name="search"]', 'timeout': 10}
                },
                {
                    'id': 'type_search_term',
                    'type': 'type',
                    'config': {
                        'element': 'input[type="search"], input[name="q"], input[name="search"]',
                        'text': product_name,
                        'clear_first': True
                    }
                },
                {
                    'id': 'click_search_button',
                    'type': 'click',
                    'config': {'element': 'button[type="submit"], input[type="submit"]'}
                },
                {
                    'id': 'wait_for_results',
                    'type': 'wait',
                    'config': {'selector': '.product, .item, [data-testid*="product"]', 'timeout': 15}
                }
            ]
        }
    
    @staticmethod
    def add_to_cart_workflow(product_selector: str, quantity: int = 1) -> Dict[str, Any]:
        """Template for add to cart workflow"""
        return {
            'name': 'Add to Cart Workflow',
            'stop_on_failure': True,
            'tasks': [
                {
                    'id': 'find_product',
                    'type': 'wait',
                    'config': {'selector': product_selector, 'timeout': 10}
                },
                {
                    'id': 'scroll_to_product',
                    'type': 'scroll',
                    'config': {'element': product_selector}
                },
                {
                    'id': 'set_quantity',
                    'type': 'type',
                    'config': {
                        'element': 'input[type="number"], select[name*="quantity"]',
                        'text': str(quantity),
                        'clear_first': True
                    }
                },
                {
                    'id': 'click_add_to_cart',
                    'type': 'click',
                    'config': {
                        'element': 'button[class*="add-to-cart"], button[class*="addToCart"], input[value*="add to cart"]'
                    }
                },
                {
                    'id': 'wait_for_confirmation',
                    'type': 'wait',
                    'config': {'selector': '.success, .added, .confirmation', 'timeout': 5}
                }
            ]
        }
    
    @staticmethod
    def login_workflow(username: str, password: str, login_url: str) -> Dict[str, Any]:
        """Template for login workflow"""
        return {
            'name': 'Login Workflow',
            'stop_on_failure': True,
            'tasks': [
                {
                    'id': 'navigate_to_login',
                    'type': 'navigate',
                    'config': {'url': login_url}
                },
                {
                    'id': 'wait_for_login_form',
                    'type': 'wait',
                    'config': {'selector': 'form, input[type="email"], input[type="text"]', 'timeout': 10}
                },
                {
                    'id': 'enter_username',
                    'type': 'type',
                    'config': {
                        'element': 'input[type="email"], input[type="text"], input[name*="user"], input[name*="email"]',
                        'text': username,
                        'clear_first': True
                    }
                },
                {
                    'id': 'enter_password',
                    'type': 'type',
                    'config': {
                        'element': 'input[type="password"]',
                        'text': password,
                        'clear_first': True
                    }
                },
                {
                    'id': 'click_login_button',
                    'type': 'click',
                    'config': {'element': 'button[type="submit"], input[type="submit"], button:contains("Login"), button:contains("Sign In")'}
                },
                {
                    'id': 'wait_for_login_success',
                    'type': 'wait',
                    'config': {'selector': '.dashboard, .profile, .account, .welcome', 'timeout': 10}
                }
            ]
        }
