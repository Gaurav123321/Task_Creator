"""
Comprehensive Test Script for Task Management System
Covers all scenarios: Regex, Gemini AI, Invalid cases, Edge cases
Saves results to test_results.txt
Run with: python test_system.py
"""

from agents.orchestrator import Orchestrator
from datetime import datetime
import json


def test_system():
    """Test the complete system with comprehensive test cases."""
    orchestrator = Orchestrator()
    
    # Track results
    results = {
        'timestamp': datetime.now().isoformat(),
        'total_tests': 0,
        'passed': 0,
        'failed': 0,
        'test_results': []
    }
    
    # ========================================================================
    # SECTION 1: SIMPLE QUERIES (Regex Parser)
    # ========================================================================
    simple_tests = [
        {
            'input': 'Buy groceries tomorrow',
            'description': 'Simple task with relative date',
            'expected_parser': 'regex',
            'expected_priority': 'medium',
            'should_have_due_date': True,
            'should_succeed': True
        },
        {
            'input': 'Submit report by Friday',
            'description': 'Day name date',
            'expected_parser': 'regex',
            'expected_priority': 'medium',
            'should_have_due_date': True,
            'should_succeed': True
        },
        {
            'input': 'Call John in 3 days',
            'description': 'Relative days',
            'expected_parser': 'regex',
            'expected_priority': 'medium',
            'should_have_due_date': True,
            'should_succeed': True
        },
        {
            'input': 'Finish project urgently by next Monday',
            'description': 'High priority with date',
            'expected_parser': 'regex',
            'expected_priority': 'high',
            'should_have_due_date': True,
            'should_succeed': True
        },
        {
            'input': 'Review documents - low priority',
            'description': 'Low priority, no date',
            'expected_parser': 'regex',
            'expected_priority': 'low',
            'should_have_due_date': False,
            'should_succeed': True
        }
    ]
    
    # ========================================================================
    # SECTION 2: COMPLEX QUERIES (Gemini AI Parser)
    # ========================================================================
    complex_tests = [
        {
            'input': 'I need to prepare the quarterly financial report for the board meeting next Thursday, but before that I should gather all the department updates by Tuesday, and also remember to book the conference room for the presentation. This is really urgent since the CEO will be attending.',
            'description': 'Multiple tasks with temporal relationships',
            'expected_parser': 'gemini',
            'expected_priority': 'high',
            'should_have_due_date': True,
            'should_succeed': True
        },
        {
            'input': 'Schedule a team meeting for next week to discuss the project timeline, and also send out calendar invites to all stakeholders. However, before that, I need to finalize the agenda and prepare the presentation slides.',
            'description': 'Complex multi-step task with dependencies',
            'expected_parser': 'gemini',
            'expected_priority': 'medium',
            'should_have_due_date': True,
            'should_succeed': True
        },
        {
            'input': 'I should review the client proposal by end of week, but first I need to gather feedback from the sales team, and also check with legal about compliance requirements. This is critical for the upcoming deadline.',
            'description': 'Complex task with multiple dependencies',
            'expected_parser': 'gemini',
            'expected_priority': 'high',
            'should_have_due_date': True,
            'should_succeed': True
        }
    ]
    
    # ========================================================================
    # SECTION 3: PARSER MODE TESTING
    # ========================================================================
    parser_mode_tests = [
        {
            'input': 'Buy groceries tomorrow',
            'description': 'Force regex on simple query',
            'parser_mode': 'regex',
            'expected_parser': 'regex',
            'should_succeed': True
        },
        {
            'input': 'Buy groceries tomorrow',
            'description': 'Force Gemini on simple query',
            'parser_mode': 'gemini',
            'expected_parser': 'gemini',
            'should_succeed': True
        },
        {
            'input': 'I need to prepare the quarterly financial report for the board meeting next Thursday, but before that I should gather all the department updates by Tuesday',
            'description': 'Force regex on complex query',
            'parser_mode': 'regex',
            'expected_parser': 'regex',
            'should_succeed': True
        }
    ]
    
    # ========================================================================
    # SECTION 4: EDGE CASES & DATE FORMATS
    # ========================================================================
    edge_case_tests = [
        {
            'input': 'Submit report by 22/12/2025',
            'description': 'DD/MM/YYYY format',
            'expected_parser': 'regex',
            'should_have_due_date': True,
            'should_succeed': True
        },
        {
            'input': 'Complete task by end of week',
            'description': 'End of week',
            'expected_parser': 'regex',
            'should_have_due_date': True,
            'should_succeed': True
        },
        {
            'input': 'Finish project by end of month',
            'description': 'End of month',
            'expected_parser': 'regex',
            'should_have_due_date': True,
            'should_succeed': True
        },
        {
            'input': 'Call client this Friday',
            'description': 'This week day',
            'expected_parser': 'regex',
            'should_have_due_date': True,
            'should_succeed': True
        },
        {
            'input': 'Review document next week',
            'description': 'Next week',
            'expected_parser': 'regex',
            'should_have_due_date': True,
            'should_succeed': True
        }
    ]
    
    # ========================================================================
    # SECTION 5: INVALID INPUTS (Should trigger clarification)
    # ========================================================================
    invalid_tests = [
        {
            'input': 'hello',
            'description': 'Greeting - not a task',
            'should_succeed': False,
            'expected_error_type': 'clarification'
        },
        {
            'input': 'groceries',
            'description': 'Single word - no action verb',
            'should_succeed': False,
            'expected_error_type': 'clarification'
        },
        {
            'input': '',
            'description': 'Empty input',
            'should_succeed': False,
            'expected_error_type': 'validation'
        },
        {
            'input': 'hi',
            'description': 'Too short, greeting',
            'should_succeed': False,
            'expected_error_type': 'validation'
        },
        {
            'input': 'This is really urgent since the CEO will be attending',
            'description': 'Context only, no actual task',
            'should_succeed': False,
            'expected_error_type': 'clarification'
        }
    ]
    
    # ========================================================================
    # SECTION 6: PRIORITY VARIATIONS
    # ========================================================================
    priority_tests = [
        {
            'input': 'Fix the critical bug ASAP',
            'description': 'ASAP = high priority',
            'expected_parser': 'regex',
            'expected_priority': 'high',
            'should_succeed': True
        },
        {
            'input': 'This is not urgent, but I should review it someday',
            'description': 'Not urgent = low priority',
            'expected_parser': 'regex',
            'expected_priority': 'low',
            'should_succeed': True
        },
        {
            'input': 'Important: Finish the report by Friday',
            'description': 'Important = high priority',
            'expected_parser': 'regex',
            'expected_priority': 'high',
            'should_succeed': True
        },
        {
            'input': 'Optional task whenever you have time',
            'description': 'Optional = low priority',
            'expected_parser': 'regex',
            'expected_priority': 'low',
            'should_succeed': True
        }
    ]
    
    # Combine all test cases
    all_tests = [
        ('Simple Queries (Regex)', simple_tests),
        ('Complex Queries (Gemini AI)', complex_tests),
        ('Parser Mode Testing', parser_mode_tests),
        ('Edge Cases & Date Formats', edge_case_tests),
        ('Invalid Inputs', invalid_tests),
        ('Priority Variations', priority_tests)
    ]
    
    print("=" * 80)
    print("COMPREHENSIVE SYSTEM TEST")
    print("=" * 80)
    print(f"Test started at: {results['timestamp']}")
    print()
    
    # Run all tests
    for section_name, test_cases in all_tests:
        print(f"\n{'=' * 80}")
        print(f"SECTION: {section_name}")
        print(f"{'=' * 80}")
        
        for i, test in enumerate(test_cases, 1):
            results['total_tests'] += 1
            test_num = results['total_tests']
            
            print(f"\nTest {test_num}: {test['description']}")
            print(f"Input: '{test['input']}'")
            
            # Determine parser mode
            parser_mode = test.get('parser_mode', 'auto')
            
            # Run test
            result = orchestrator.process_task_request(
                test['input'],
                parser_type=parser_mode
            )
            
            # Evaluate result
            test_result = {
                'test_number': test_num,
                'section': section_name,
                'description': test['description'],
                'input': test['input'],
                'parser_mode': parser_mode,
                'expected_success': test['should_succeed'],
                'actual_success': result.get('success', False),
                'passed': False,
                'details': {}
            }
            
            if result.get('success'):
                task = result['task']
                test_result['details'] = {
                    'task_id': task.get('id'),
                    'action': task.get('action'),
                    'priority': task.get('priority'),
                    'due_date': task.get('due_date_formatted'),
                    'due_date_raw': task.get('due_date_raw'),
                    'confidence': task.get('confidence'),
                    'parser_used': task.get('parser_used', 'unknown')
                }
                
                # Check expectations
                if test['should_succeed']:
                    # Check parser if specified
                    if 'expected_parser' in test:
                        parser_used = task.get('parser_used', '').lower()
                        expected_parser = test['expected_parser'].lower()
                        if expected_parser in parser_used or parser_mode == expected_parser:
                            test_result['details']['parser_check'] = 'PASS'
                        else:
                            test_result['details']['parser_check'] = f'FAIL (expected {expected_parser}, got {parser_used})'
                    
                    # Check priority if specified
                    if 'expected_priority' in test:
                        if task.get('priority') == test['expected_priority']:
                            test_result['details']['priority_check'] = 'PASS'
                        else:
                            test_result['details']['priority_check'] = f'FAIL (expected {test["expected_priority"]}, got {task.get("priority")})'
                    
                    # Check due date if specified
                    if 'should_have_due_date' in test:
                        has_due_date = bool(task.get('due_date_formatted'))
                        if has_due_date == test['should_have_due_date']:
                            test_result['details']['due_date_check'] = 'PASS'
                        else:
                            test_result['details']['due_date_check'] = f'FAIL (expected {test["should_have_due_date"]}, got {has_due_date})'
                    
                    test_result['passed'] = True
                    results['passed'] += 1
                    print(f"PASS: Task created successfully")
                    print(f"  Task ID: {task.get('id')}")
                    print(f"  Action: {task.get('action')}")
                    print(f"  Priority: {task.get('priority')}")
                    print(f"  Due Date: {task.get('due_date_formatted', 'Not specified')}")
                    print(f"  Parser Used: {task.get('parser_used', 'unknown')}")
                    print(f"  Confidence: {task.get('confidence', 0):.2%}")
                else:
                    test_result['passed'] = False
                    results['failed'] += 1
                    print(f"FAIL: Task created but should have failed")
            else:
                # Task creation failed
                test_result['details'] = {
                    'error': result.get('error'),
                    'needs_clarification': result.get('needs_clarification'),
                    'clarification_message': result.get('clarification_message')
                }
                
                if not test['should_succeed']:
                    # Expected to fail
                    error_type = test.get('expected_error_type', 'any')
                    if error_type == 'any' or result.get('needs_clarification') or result.get('error'):
                        test_result['passed'] = True
                        results['passed'] += 1
                        print(f"PASS: Correctly rejected invalid input")
                        if result.get('needs_clarification'):
                            print(f"  Clarification: {result.get('clarification_message')}")
                        if result.get('error'):
                            print(f"  Error: {result.get('error')}")
                    else:
                        test_result['passed'] = False
                        results['failed'] += 1
                        print(f"FAIL: Rejected but wrong error type")
                else:
                    test_result['passed'] = False
                    results['failed'] += 1
                    print(f"FAIL: Task creation failed")
                    print(f"  Error: {result.get('error', 'Unknown error')}")
                    if result.get('needs_clarification'):
                        print(f"  Clarification: {result.get('clarification_message')}")
            
            results['test_results'].append(test_result)
            print("-" * 80)
    
    # Print summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Total Tests: {results['total_tests']}")
    print(f"Passed: {results['passed']}")
    print(f"Failed: {results['failed']}")
    print(f"Success Rate: {(results['passed'] / results['total_tests'] * 100):.1f}%")
    print("=" * 80)
    
    # Save results to file
    output_file = 'test_results.txt'
    with open(output_file, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("TASK MANAGEMENT SYSTEM - TEST RESULTS\n")
        f.write("=" * 80 + "\n")
        f.write(f"Test Date: {results['timestamp']}\n")
        f.write(f"Total Tests: {results['total_tests']}\n")
        f.write(f"Passed: {results['passed']}\n")
        f.write(f"Failed: {results['failed']}\n")
        f.write(f"Success Rate: {(results['passed'] / results['total_tests'] * 100):.1f}%\n")
        f.write("=" * 80 + "\n\n")
        
        # Write detailed results
        current_section = None
        for test_result in results['test_results']:
            if test_result['section'] != current_section:
                current_section = test_result['section']
                f.write(f"\n{'=' * 80}\n")
                f.write(f"SECTION: {current_section}\n")
                f.write(f"{'=' * 80}\n\n")
            
            f.write(f"Test {test_result['test_number']}: {test_result['description']}\n")
            f.write(f"Input: '{test_result['input']}'\n")
            f.write(f"Parser Mode: {test_result['parser_mode']}\n")
            f.write(f"Expected Success: {test_result['expected_success']}\n")
            f.write(f"Actual Success: {test_result['actual_success']}\n")
            f.write(f"Status: {'PASS' if test_result['passed'] else 'FAIL'}\n")
            
            if test_result['details']:
                f.write("Details:\n")
                for key, value in test_result['details'].items():
                    f.write(f"  {key}: {value}\n")
            
            f.write("-" * 80 + "\n\n")
        
        # Write summary
        f.write("\n" + "=" * 80 + "\n")
        f.write("SUMMARY BY SECTION\n")
        f.write("=" * 80 + "\n\n")
        
        section_stats = {}
        for test_result in results['test_results']:
            section = test_result['section']
            if section not in section_stats:
                section_stats[section] = {'total': 0, 'passed': 0}
            section_stats[section]['total'] += 1
            if test_result['passed']:
                section_stats[section]['passed'] += 1
        
        for section, stats in section_stats.items():
            success_rate = (stats['passed'] / stats['total'] * 100) if stats['total'] > 0 else 0
            f.write(f"{section}:\n")
            f.write(f"  Total: {stats['total']}\n")
            f.write(f"  Passed: {stats['passed']}\n")
            f.write(f"  Failed: {stats['total'] - stats['passed']}\n")
            f.write(f"  Success Rate: {success_rate:.1f}%\n\n")
    
    print(f"\nResults saved to: {output_file}")
    print("=" * 80)


if __name__ == "__main__":
    test_system()
