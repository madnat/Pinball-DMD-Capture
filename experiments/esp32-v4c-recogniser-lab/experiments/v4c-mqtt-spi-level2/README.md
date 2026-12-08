# V4c early DCLK sample with level-2 SPI interrupt

This comparison requests `ESP_INTR_FLAG_LEVEL2` when initializing the
SPI slave on core 1. All other acquisition and network behavior follows
the [early-sampling experiment](../v4c-mqtt-early-sample/README.md).
Use `mqtt_stream` for the streaming timing comparison.
