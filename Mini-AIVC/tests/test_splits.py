from __future__ import annotations

import numpy as np
import pytest

from dataset.splits import (
    assert_no_perturbation_overlap,
    perturbation_split,
    stratified_split,
)


def test_stratified_split_covers_all_cells(synthetic_data):
    train, test = stratified_split(synthetic_data.obs, "cell_type", test_size=0.25, seed=3)
    assert len(train) + len(test) == len(synthetic_data.obs)
    assert len(np.intersect1d(train, test)) == 0
    assert len(np.unique(np.concatenate([train, test]))) == len(synthetic_data.obs)


def test_stratified_split_is_reproducible(synthetic_data):
    a = stratified_split(synthetic_data.obs, "cell_type", test_size=0.25, seed=3)
    b = stratified_split(synthetic_data.obs, "cell_type", test_size=0.25, seed=3)
    assert np.array_equal(a[0], b[0])
    assert np.array_equal(a[1], b[1])


def test_stratified_split_has_every_class_in_train_and_test(synthetic_data):
    train, test = stratified_split(synthetic_data.obs, "cell_type", test_size=0.25, seed=3)
    train_labels = set(synthetic_data.obs.iloc[train]["cell_type"])
    test_labels = set(synthetic_data.obs.iloc[test]["cell_type"])
    assert train_labels == test_labels


def test_perturbation_split_has_no_overlap(synthetic_data):
    train, val, test = perturbation_split(
        synthetic_data.obs,
        test_perturbations=["pert_1", "pert_2"],
        val_perturbations=["pert_3"],
    )
    assert len(train) + len(val) + len(test) == len(synthetic_data.obs)
    assert set(synthetic_data.obs.iloc[train]["perturbation"]).isdisjoint({"pert_1", "pert_2"})
    assert_no_perturbation_overlap(synthetic_data.obs, train, test)


def test_perturbation_overlap_raises(synthetic_data):
    train, _, test = perturbation_split(synthetic_data.obs, test_perturbations=["pert_1"])
    with pytest.raises(ValueError):
        assert_no_perturbation_overlap(synthetic_data.obs, np.arange(len(synthetic_data.obs)), test)
