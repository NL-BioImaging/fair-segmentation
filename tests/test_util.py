import os

from fair_segmentation.util import folder_outputs, output_folders


def test_output_folders_of_all_widgets(tmp_path):
    widget_params = {
        'Measure Labels (empanada-napari)': {'labels_layer': None, 'export_csv': True, 'save_dir': tmp_path / 'm'},
        'Create Tiles (empanada-napari)': {'image_path': 'x.tif', 'save_directory': tmp_path / 'tiles'},
        'Export Model (empanada-napari)': {'export_path': tmp_path / 'm'},
        'Finetune (empanada-napari)': {'train_dir': tmp_path / 'train', 'model_dir': tmp_path / 'models'},
        '2D Inference (empanada-napari)': {'output_dir': '', 'outputDirectory': None},
    }
    assert output_folders(widget_params) == [str(tmp_path / 'm'), str(tmp_path / 'tiles')]


def test_folder_outputs(tmp_path):
    crate = tmp_path / 'output'
    crate.mkdir()
    for name in ('empanada_seg_2d_measurements.csv', 'ro-crate-metadata.json'):
        (crate / name).write_text('x')
    (crate / 'image.ome.zarr').mkdir()
    tiles = tmp_path / 'tiles'
    tiles.mkdir()

    outputs = folder_outputs([crate, tiles, str(crate), tmp_path / 'never written', tmp_path], crate,
                             exclude=[crate / 'image.ome.zarr', crate / 'ro-crate-metadata.json'])

    assert outputs == [str(crate / 'empanada_seg_2d_measurements.csv'), str(tiles)]

    # since the last run: what was there before (the crate's files, a store, a copied record file, an input saved
    # next to it, earlier measurements, a folder untouched since) is not this run's; what was written since is
    for name in ('fame.json', 'input.tif'):
        (crate / name).write_text('x')
    (tiles / 'old').mkdir()
    (tiles / 'old' / 'tile.tif').write_text('x')
    untouched = tmp_path / 'untouched'
    untouched.mkdir()
    (untouched / 'tile.tif').write_text('x')
    for root, folders, files in os.walk(tmp_path):
        for name in folders + files + ['.']:
            os.utime(os.path.join(root, name), (1000, 1000))
    (crate / 'mito_measurements.csv').write_text('x')
    (tiles / 'old' / 'tile2.tif').write_text('x')
    for path in (crate / 'mito_measurements.csv', tiles / 'old' / 'tile2.tif', tiles / 'old'):
        os.utime(path, (3000, 3000))

    assert folder_outputs([crate, tiles, untouched], crate, since=2000) == [str(crate / 'mito_measurements.csv'),
                                                                            str(tiles)]


def test_crate_folder_not_written_yet(tmp_path):
    assert folder_outputs([tmp_path / 'output'], tmp_path / 'output') == []

