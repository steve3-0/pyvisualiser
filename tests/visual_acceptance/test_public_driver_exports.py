def test_graphics_driver_pi_is_available_from_public_package_api():
    from pyvisualiser import GraphicsDriverPi
    from pyvisualiser.core.displaydriver import GraphicsDriverGL
    assert GraphicsDriverPi is GraphicsDriverGL
