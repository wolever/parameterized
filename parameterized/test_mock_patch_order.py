import os
from unittest import SkipTest, TestCase
try:
    from unittest import mock
except ImportError:
    import mock

from parameterized import parameterized


@mock.patch("os.getpid", return_value=54321)
class TestClassPatchWithParameterizedExpand(TestCase):
    @parameterized.expand([(42,), (99,)])
    @mock.patch("os.umask", return_value=0)
    def test_expand_with_method_and_class_patch(self, value, mock_umask, mock_getpid):
        self.assertIn(value, (42, 99))
        self.assertEqual(os.umask(0), 0)
        self.assertEqual(os.getpid(), 54321)
        mock_umask.assert_called_once_with(0)
        mock_getpid.assert_called_once_with()

    @parameterized.expand([(7,)])
    def test_expand_with_class_patch_only(self, mock_getpid, value):
        self.assertEqual(value, 7)
        self.assertEqual(os.getpid(), 54321)
        mock_getpid.assert_called_once_with()


class TestMockPatchOrder(TestCase):
    def test_patch_above_parameterized_raises(self):
        with self.assertRaises(TypeError) as ctx:
            @mock.patch("os.fdopen")
            @parameterized([(42,)])
            def test_method(foo, mock_fdopen):
                pass

        self.assertIn("below @parameterized", str(ctx.exception))

    def test_patch_above_parameterized_skip_on_empty_raises(self):
        with self.assertRaises(TypeError) as ctx:
            @mock.patch("os.fdopen")
            @parameterized([], skip_on_empty=True)
            def test_method(foo, mock_fdopen):
                pass

        self.assertIn("below @parameterized", str(ctx.exception))

    def test_patch_above_parameterized_expand_raises(self):
        with self.assertRaises(TypeError) as ctx:
            class DummyTest(TestCase):
                @mock.patch("os.fdopen")
                @parameterized.expand([(42,)])
                def test_method(self, foo, mock_fdopen):
                    pass

        self.assertIn("below @parameterized.expand", str(ctx.exception))

    def test_patch_above_parameterized_expand_skip_on_empty_raises(self):
        with self.assertRaises(TypeError) as ctx:
            class DummyTest(TestCase):
                @mock.patch("os.fdopen")
                @parameterized.expand([], skip_on_empty=True)
                def test_method(self, foo, mock_fdopen):
                    pass

        self.assertIn("below @parameterized.expand", str(ctx.exception))

    def test_patch_object_and_multiple_above_parameterized_raise(self):
        with self.assertRaises(TypeError):
            @mock.patch.object(os, "getpid")
            @parameterized([(42,)])
            def test_obj(foo, mock_getpid):
                pass

        with self.assertRaises(TypeError):
            @mock.patch.multiple("os", umask=mock.DEFAULT)
            @parameterized.expand([(42,)])
            def test_mult(foo, umask):
                pass

    @parameterized.expand([(42,), (99,)])
    @mock.patch("os.getpid", return_value=12345)
    def test_patch_below_parameterized_expand_works(self, value, mock_getpid):
        self.assertIn(value, (42, 99))
        self.assertEqual(os.getpid(), 12345)
        mock_getpid.assert_called_once_with()

    def test_patch_below_parameterized_works(self):
        @parameterized([(42,)])
        @mock.patch("os.getpid", return_value=6789)
        def inner(value, mock_getpid):
            return value, os.getpid(), mock_getpid.call_count

        results = [func(*args, kwargs) for func, *args, kwargs in inner()]
        self.assertEqual(results, [(42, 6789, 1)])

    def test_patch_both_above_and_below_parameterized_raises(self):
        with self.assertRaises(TypeError):
            @mock.patch("os.umask")
            @parameterized([(42,)])
            @mock.patch("os.getpid")
            def inner(value, mock_getpid, mock_umask):
                pass

    def test_patch_both_above_and_below_parameterized_expand_raises(self):
        with self.assertRaises(TypeError) as ctx:
            class DummyTest(TestCase):
                @mock.patch("os.umask")
                @parameterized.expand([(42,)])
                @mock.patch("os.getpid")
                def test_method(self, value, mock_getpid, mock_umask):
                    pass

        self.assertIn("below @parameterized.expand", str(ctx.exception))

    def test_patch_above_async_parameterized_expand_raises(self):
        with self.assertRaises(TypeError) as ctx:
            class DummyTest(TestCase):
                @mock.patch("os.fdopen")
                @parameterized.expand([(42,)])
                async def test_async_method(self, value, mock_fdopen):
                    pass

        self.assertIn("below @parameterized.expand", str(ctx.exception))

    def test_class_patch_with_parameterized_works(self):
        @mock.patch("os.getpid", return_value=1111)
        class DummyGeneratorTests(object):
            @parameterized([(42, 51)])
            @mock.patch("os.umask", return_value=2222)
            def test_with_method_and_class_patch(self, foo, bar, mock_umask, mock_getpid):
                return foo, bar, os.umask(0), os.getpid(), mock_umask._mock_name, mock_getpid._mock_name

            @parameterized([(7,)])
            def test_with_class_patch_only(self, foo, mock_getpid):
                return foo, os.getpid(), mock_getpid._mock_name

            @parameterized([], skip_on_empty=True)
            def test_empty_with_class_patch(self, foo, mock_getpid):
                pass

        instance = DummyGeneratorTests()
        results_both = [
            func(*args, kwargs)
            for func, *args, kwargs in instance.test_with_method_and_class_patch()
        ]
        self.assertEqual(results_both, [(42, 51, 2222, 1111, "umask", "getpid")])

        results_class_only = [
            func(*args, kwargs)
            for func, *args, kwargs in instance.test_with_class_patch_only()
        ]
        self.assertEqual(results_class_only, [(7, 1111, "getpid")])

        with self.assertRaises(SkipTest):
            instance.test_empty_with_class_patch()

    def test_class_patch_with_parameterized_expand_skip_on_empty_works(self):
        @mock.patch("os.getpid", return_value=1111)
        class DummyExpandSkipTests(TestCase):
            @parameterized.expand([], skip_on_empty=True)
            def test_empty(self, value, mock_getpid):
                pass

        with self.assertRaises(SkipTest):
            DummyExpandSkipTests("test_empty").test_empty()
