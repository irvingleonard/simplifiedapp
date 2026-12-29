#python
'''
Testing of argparse handling in simplifiedapp
'''

from io import StringIO
from unittest import TestCase
from unittest.mock import patch

import asyncio
import io
import pathlib
import sys
import unittest
import unittest.mock

from simplifiedapp import main


def empty_callable():
	return 'Ok from test_main.'


async def async_greeting(name, *, prefix='Hello') -> str:
	await asyncio.sleep(0)
	return f'{prefix}, {name}!'


def wrapped_greeting(name):
	return async_greeting(name)


class AsyncCommands:
	@staticmethod
	async def fail():
		await asyncio.sleep(0)
		raise ValueError('command failed')


class TestMain(TestCase):
	'''
	Tests for the "main" function
	'''
	
	def setUp(self):
		self.test_object = main
		self.maxDiff = None
		# sys.path.append(str(pathlib.Path( __file__ ).parent / 'fixtures'))

	@patch('sys.stdout', new_callable=StringIO)
	def test_async_function(self, mock_stdout):
		self.test_object(async_greeting, ['Ada', '--async-greeting-prefix', 'Hi'])
		self.assertEqual('Hi, Ada!', mock_stdout.getvalue())

	@patch('sys.stdout', new_callable=StringIO)
	def test_function_returning_coroutine(self, mock_stdout):
		self.test_object(wrapped_greeting, ['Ada'])
		self.assertEqual('Hello, Ada!', mock_stdout.getvalue())

	def test_async_method_exception(self):
		with self.assertRaisesRegex(ValueError, 'command failed'):
			self.test_object(AsyncCommands.fail, [])

	@patch('sys.stdout', new_callable=StringIO)
	def test_sync_function(self, mock_stdout):
		self.test_object(empty_callable, [])
		self.assertEqual('Ok from test_main.', mock_stdout.getvalue())

	@patch('sys.stdout', new_callable=StringIO)
	def _test_empty_function(self, mock_stdout):
		'''
		Test "main" with empty function signature
		'''
		
		def fixture_empty_function():
			pass

		# self.assertEqual({}, self.test_object(target=fixture_empty_function))
		self.test_object(fixture_empty_function, [])
		self.assertEqual('None\n', mock_stdout.getvalue())
	
	@unittest.mock.patch('sys.stdout', new_callable=io.StringIO)
	def _test_run_simple_class(self, mock_stdout):
		'''
		Test callable_args with a simple class
		'''
		
		class FixtureSimpleClass:
			def __init__(self, *args, **kwargs):
				pass
			def __repr__(self):
				return 'FixtureSimpleClass'
		
		self.test_object(FixtureSimpleClass, [])
		self.assertEqual('FixtureSimpleClass\n', mock_stdout.getvalue())

	@unittest.mock.patch('sys.stdout', new_callable=io.StringIO)
	def _test_run_class_method(self, mock_stdout):
		'''
		Test a class with a simple method
		'''
		
		class FixtureClassWMethod:
			def test_method(self):
				return 'Ok from test_method.'
		
		self.test_object(FixtureClassWMethod, ['test_method'])
		self.assertEqual('Ok from test_method.', mock_stdout.getvalue())

	@unittest.mock.patch('sys.stdout', new_callable=io.StringIO)
	def _test_error_empty_module(self, mock_stdout):
		'''
		Test error: empty module (no executable)
		'''
		
		import fixture_empty_module

		self.assertRaises(RuntimeError, self.test_object, fixture_empty_module, [])

	@unittest.mock.patch('sys.stdout', new_callable=io.StringIO)
	def _test_run_target_none(self, mock_stdout):
		'''
		Test with a simple method as str
		'''
		
		self.test_object(None, ['empty_callable'])
		self.assertEqual('Ok from test_main.', mock_stdout.getvalue())

	@unittest.mock.patch('sys.stdout', new_callable=io.StringIO)
	def _test_run_target_math(self, mock_stdout):
		'''
		Test with the builtin sys module
		'''
		
		self.test_object('sys', ['get_coroutine_origin_tracking_depth'])
		self.assertEqual('{}\n'.format(sys.get_coroutine_origin_tracking_depth()), mock_stdout.getvalue())

	@unittest.mock.patch('sys.stdout', new_callable=io.StringIO)
	def _test_run_target_parent_str(self, mock_stdout):
		'''
		Test with a module's member as a str
		'''
		
		self.test_object('empty_callable', [])
		self.assertEqual('Ok from test_main.', mock_stdout.getvalue())

	@unittest.mock.patch('sys.stdout', new_callable=io.StringIO)
	def _test_run_target_3rd_party_module(self, mock_stdout):
		'''
		Test with a 3rd party module (setuptools)
		'''
		
		self.test_object('setuptools', ['findall', '--dir', str(pathlib.Path( __file__ ).parent / 'fixtures' / 'module_dir_regular_file')])
		self.assertEqual(str([str(pathlib.Path( __file__ ).parent / 'fixtures' / 'module_dir_regular_file' / 'test_file')]) + '\n', mock_stdout.getvalue())

	def _test_run_target_missing_3rd_party_module(self):
		'''
		Test with a missing (hopefully) 3rd party module
		'''
		
		self.assertRaises(ValueError, self.test_object, 'setuptool_please_dont_exist', [])

	@unittest.mock.patch('sys.stdout', new_callable=io.StringIO)
	def _test_run_input_file(self, mock_stdout):
		'''
		Test with simple function and input_file
		'''
		
		def fixture_empty_function():
			return 'Ok from the input_file test.'

		self.test_object(fixture_empty_function, ['--input-file', str(pathlib.Path( __file__ ).parent / 'fixtures' / 'fixture_empty_config_file.ini'), 'ini'])
		self.assertEqual('Ok from the input_file test.', mock_stdout.getvalue())

	@unittest.mock.patch('sys.stdout', new_callable=io.StringIO)
	def _test_syslog_logging(self, mock_stdout):
		'''
		Test logging to syslog
		'''
		
		def fixture_empty_function():
			pass

		result = self.test_object(fixture_empty_function, ['--log-to-syslog'])
		self.assertEqual('None\n', mock_stdout.getvalue())
		