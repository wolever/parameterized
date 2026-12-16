import sys
from unittest import TestCase

from parameterized import parameterized_class


@parameterized_class(("x",), [(1,), (2,)])
@parameterized_class(("y",), [(10,), (20,)])
class TestNestedTupleParameterizedClass(TestCase):
    def test_values(self):
        self.assertIn(self.x, (1, 2))
        self.assertIn(self.y, (10, 20))


@parameterized_class([{"a": "alpha"}, {"a": "beta"}])
@parameterized_class([{"b": "one"}, {"b": "two"}])
class TestNestedDictParameterizedClass(TestCase):
    def setUp(self):
        super(TestNestedDictParameterizedClass, self).setUp()
        self.setup_ran = True

    def test_values(self):
        self.assertTrue(self.setup_ran)
        self.assertIn(self.a, ("alpha", "beta"))
        self.assertIn(self.b, ("one", "two"))


@parameterized_class(("x",), [(1,), (2,)])
@parameterized_class(("y",), [(10,), (20,)])
@parameterized_class(("z",), [(100,), (200,)])
class TestThreeLevelNestedParameterizedClass(TestCase):
    def test_sum(self):
        self.assertIn(self.x, (1, 2))
        self.assertIn(self.y, (10, 20))
        self.assertIn(self.z, (100, 200))


@parameterized_class({"x": x} for x in (1, 2))
@parameterized_class({"y": y} for y in (10, 20))
class TestNestedGeneratorParameterizedClass(TestCase):
    def test_values(self):
        self.assertIn(self.x, (1, 2))
        self.assertIn(self.y, (10, 20))


class TestNestedParameterizedClassBehavior(TestCase):
    def test_nested_tuple_generated_classes_and_execution(self):
        mod = sys.modules[__name__]
        generated = [
            getattr(mod, name)
            for name in dir(mod)
            if name.startswith("TestNestedTupleParameterizedClass_")
        ]
        self.assertEqual(len(generated), 4)
        self.assertFalse(hasattr(mod, "TestNestedTupleParameterizedClass_0"))
        self.assertFalse(hasattr(mod, "TestNestedTupleParameterizedClass_1"))
        self.assertFalse(hasattr(TestNestedTupleParameterizedClass, "test_values"))
        pairs = set()
        for cls in generated:
            inst = cls("test_values")
            inst.test_values()
            pairs.add((cls.x, cls.y))
        self.assertEqual(pairs, {(1, 10), (1, 20), (2, 10), (2, 20)})

    def test_nested_dict_generated_classes_and_execution(self):
        mod = sys.modules[__name__]
        generated = [
            getattr(mod, name)
            for name in dir(mod)
            if name.startswith("TestNestedDictParameterizedClass_")
        ]
        self.assertEqual(len(generated), 4)
        self.assertFalse(hasattr(mod, "TestNestedDictParameterizedClass_0_one"))
        self.assertFalse(hasattr(mod, "TestNestedDictParameterizedClass_1_two"))
        self.assertFalse(hasattr(TestNestedDictParameterizedClass, "test_values"))
        pairs = set()
        for cls in generated:
            inst = cls("test_values")
            inst.setUp()
            inst.test_values()
            pairs.add((cls.a, cls.b))
        self.assertEqual(
            pairs,
            {
                ("alpha", "one"),
                ("alpha", "two"),
                ("beta", "one"),
                ("beta", "two"),
            },
        )

    def test_three_level_nested_generated_classes(self):
        mod = sys.modules[__name__]
        generated = [
            getattr(mod, name)
            for name in dir(mod)
            if name.startswith("TestThreeLevelNestedParameterizedClass_")
        ]
        self.assertEqual(len(generated), 8)
        triples = {(cls.x, cls.y, cls.z) for cls in generated}
        self.assertEqual(
            triples,
            {
                (x, y, z)
                for x in (1, 2)
                for y in (10, 20)
                for z in (100, 200)
            },
        )

    def test_nested_generator_generated_classes(self):
        mod = sys.modules[__name__]
        generated = [
            getattr(mod, name)
            for name in dir(mod)
            if name.startswith("TestNestedGeneratorParameterizedClass_")
        ]
        self.assertEqual(len(generated), 4)
        pairs = {(cls.x, cls.y) for cls in generated}
        self.assertEqual(pairs, {(1, 10), (1, 20), (2, 10), (2, 20)})
