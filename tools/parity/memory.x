/* QEMU's `mps2-an385`: 4 MB of code and 4 MB of data. */
MEMORY
{
  FLASH : ORIGIN = 0x00000000, LENGTH = 4M
  RAM   : ORIGIN = 0x20000000, LENGTH = 4M
}
