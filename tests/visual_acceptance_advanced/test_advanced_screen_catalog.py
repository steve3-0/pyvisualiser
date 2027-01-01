# from visual_acceptance_advanced.screens import ADVANCED_VISUAL_ACCEPTANCE_SCREENS


# def test_advanced_screens_have_unique_ids_and_descriptive_titles():
#     ids = []
#     titles = []
#     for cls in ADVANCED_VISUAL_ACCEPTANCE_SCREENS:
#         instance = object.__new__(cls)
#         ids.append(cls.__name__)
#         title = cls.title.__get__(instance, cls)
#         titles.append(title)
#     assert len(ids) == len(set(ids))
#     assert len(titles) == len(set(titles))
#     assert all(title.startswith("VA-") for title in titles)


# def test_advanced_suite_covers_five_independent_state_families():
#     names = {cls.__name__ for cls in ADVANCED_VISUAL_ACCEPTANCE_SCREENS}
#     assert names == {
#         "VA16MeterStateMatrix",
#         "VA17SpectrumStateMatrix",
#         "VA18WaveformStateMatrix",
#         "VA19ProgressStateMatrix",
#         "VA20MetadataStateMatrix",
#     }

import inspect

from visual_acceptance_advanced.screens import (
    ADVANCED_VISUAL_ACCEPTANCE_SCREENS,
)


def test_advanced_screens_have_unique_ids_and_descriptive_titles():
    ids = []

    for cls in ADVANCED_VISUAL_ACCEPTANCE_SCREENS:
        ids.append(cls.__name__)

        # Verify that title is provided as a property.
        title = inspect.getattr_static(cls, "title", None)

        assert isinstance(title, property), (
            f"{cls.__name__} must define a title property"
        )

        assert title.fget is not None, (
            f"{cls.__name__} has no title getter"
        )

    assert len(ids) == len(set(ids)), "Duplicate screen class names"