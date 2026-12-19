idf_component_register(SRCS "main.cpp" "network.cpp" "lab_core.cpp" "patterns.cpp" "replay.cpp"
    INCLUDE_DIRS "."
    REQUIRES esp_driver_parlio esp_driver_pcnt esp_driver_gpio esp_driver_spi
             esp_timer esp_wifi esp_event esp_netif nvs_flash lwip)
