import os
import asyncio
from bleak import BleakClient

BMS_MAC = os.environ.get("BMS_MAC", "")
UUID_DATA = "0000ff01-0000-1000-8000-00805f9b34fb"
CMD_BASIC_INFO = bytearray([0xDD, 0xA5, 0x03, 0x00, 0xFF, 0xFD, 0x77])

async def bms_minimal_test():
    print(f"Connecting to {BMS_MAC}...")
    try:
        # We increase the timeout significantly for the handshake
        async with BleakClient(BMS_MAC, timeout=40.0) as client:
            print("Connected! Waiting 5 seconds for signal to settle...")
            await asyncio.sleep(5)
            
            # Check if we can just read the name without writing first
            # This tests if the link is stable enough for basic metadata
            services = await client.get_services()
            print("Services discovered. Link is stable enough for metadata.")
            
            print("Sending Request...")
            await client.write_gatt_char(UUID_DATA, CMD_BASIC_INFO, response=False)
            await asyncio.sleep(2)
            
            data = await client.read_gatt_char(UUID_DATA)
            if data:
                print(f"SUCCESS! Voltage bytes: {data[4:6].hex()}")
    except Exception as e:
        print(f"Final Link Failure: {e}")

if __name__ == "__main__":
    asyncio.run(bms_minimal_test())