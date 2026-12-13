/*
;    Project:       Open Vehicle Monitor System
;    Date:          3rd February 2026
;
;    Changes:
;    1.0  Initial release
;
;    (C) 2011       Michael Stegen / Stegen Electronics
;    (C) 2011-2017  Mark Webb-Johnson
;    (C) 2011       Sonny Chen @ EPRO/DX
;
; Permission is hereby granted, free of charge, to any person obtaining a copy
; of this software and associated documentation files (the "Software"), to deal
; in the Software without restriction, including without limitation the rights
; to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
; copies of the Software, and to permit persons to whom the Software is
; furnished to do so, subject to the following conditions:
;
; The above copyright notice and this permission notice shall be included in
; all copies or substantial portions of the Software.
;
; THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
; IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
; FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
; AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
; LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
; OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
; THE SOFTWARE.
*/

#ifndef __OVMS_PARTITIONS_H__
#define __OVMS_PARTITIONS_H__

#include <string>
#include <esp_partition.h>
#include <esp_ota_ops.h>
#include "ovms_command.h"

#define PARTITION_TABLE_SIZE 0x0C00   // Maximum size of the partition table (32 bytes per partition record x 96 partitions)
#define PARTITION_TABLE_BLOCK_SIZE  0x1000   // Size allocated for the partition table in flash
#define PARTITION_TABLE_RECORD_SIZE 32       // Size of the partition table record (32 bytes)
#define PARTITION_ENTRY_MAGIC 0x50aa
#define PARTITION_MD5_MAGIC 0xebeb

typedef struct __attribute__((packed))   // Partition table normal record (30 bytes)
  {
  uint8_t type;                       // Partition type (1 byte in flash)
  uint8_t subtype;                    // Partition subtype (1 byte in flash)
  uint32_t address;                   // Starting address of the partition in flash
  uint32_t size;                      // Size of the partition in flash (specified in bytes)
  char     label[16];                 // Partition label (should be zero termninated, but not if 16 characters in size)
  uint32_t flags;                     // Flags
  } ovms_esp_partition_entry_t;

typedef struct __attribute__((packed))   // Partition table MD5 checksum record (30 bytes)
  {
  uint8_t allffs[14];                 // 14 bytes of 0xff padding
  uint8_t digest[16];                 // MD5 checksum of the partition table
  } ovms_esp_partition_md5_t;

typedef struct __attribute__((packed))   // Partition table record (32 bytes)
  {
  uint16_t magic_id;                  // Magic ID (0x50aa for partition entry, 0xebeb for MD5 checksum terminator)
  union
    {
    ovms_esp_partition_entry_t entry;
    ovms_esp_partition_md5_t md5;
    } data;
  } ovms_esp_partition_t;

// Flash partition version
typedef enum
  {
  OVMS_FlashPartition_Unknown,    // Unknown partition format (or not yet discovered)
  OVMS_FlashPartition_30,         // Original v3 partition format (factory, ota1, ota2, 1MB store)
  OVMS_FlashPartition_34,         // Transitory in-upgrade partition format (factory, ota1, ota2, dual store)
  OVMS_FlashPartition_35,         // New partition format (ota1, ota2, no factory, maximized store)
  } ovms_flashpartition_t;

extern const char* ovms_partition_type_name(esp_partition_type_t type);
extern const char* ovms_partition_subtype_name(esp_partition_type_t type, esp_partition_subtype_t subtype);

extern size_t ovms_partition_table_find(void);
extern ovms_esp_partition_t* ovms_partition_table_read(size_t offset, bool useinternalram = false);
extern void ovms_partition_table_free(ovms_esp_partition_t* table);

/**
 * OvmsPartitionTable: RAII owner of a partition table from ovms_partition_table_read(),
 * released by ovms_partition_table_free().
 *
 *   OvmsPartitionTable table(ovms_partition_table_read(offset, true));
 *   if (!table) return false;
 *   for (ovms_esp_partition_t *p = table.get(); p->magic_id == PARTITION_ENTRY_MAGIC; p++) ...
 *
 * The guard only adopts the pointer: the RAM type (internal / SPIRAM) is chosen by the
 * caller of ovms_partition_table_read().
 */
class OvmsPartitionTable
  {
  public:
    explicit OvmsPartitionTable(ovms_esp_partition_t* table) : m_table(table) {}
    OvmsPartitionTable(const OvmsPartitionTable& src) = delete; // copying not allowed
    OvmsPartitionTable& operator=(const OvmsPartitionTable& src) = delete;
    ~OvmsPartitionTable() { reset(); }

  public:
    // Free the current table (if any) and take ownership of another one
    void reset(ovms_esp_partition_t* table = NULL)
      {
      if (m_table)
        ovms_partition_table_free(m_table);
      m_table = table;
      }
    // Give up ownership without freeing
    ovms_esp_partition_t* release()
      {
      ovms_esp_partition_t* table = m_table;
      m_table = NULL;
      return table;
      }

  public:
    ovms_esp_partition_t* get() const { return m_table; }
    explicit operator bool() const { return m_table != NULL; }

  protected:
    ovms_esp_partition_t* m_table;
  };

/**
 * OvmsOtaHandle: owner of an esp_ota_handle_t from esp_ota_begin().
 *
 *   OvmsOtaHandle otah;
 *   esp_err_t err = otah.Begin(target, size);
 *   if (err != ESP_OK) return;
 *   esp_ota_write(otah.get(), buf, len);
 *   err = otah.End();     // finalise & validate, check the result
 *
 * The destructor is the safety net for the error exits: it calls esp_ota_end()
 * (not esp_ota_abort(), to keep the behaviour of the manual code) if the operation
 * has been started and not yet ended.
 */
class OvmsOtaHandle
  {
  public:
    OvmsOtaHandle() : m_handle(0), m_armed(false) {}
    OvmsOtaHandle(const OvmsOtaHandle& src) = delete; // copying not allowed
    OvmsOtaHandle& operator=(const OvmsOtaHandle& src) = delete;
    ~OvmsOtaHandle() { End(); }

  public:
    // Start the OTA operation; the guard is armed only if esp_ota_begin() succeeds
    esp_err_t Begin(const esp_partition_t* partition, size_t image_size)
      {
      End();
      esp_err_t err = esp_ota_begin(partition, image_size, &m_handle);
      m_armed = (err == ESP_OK);
      return err;
      }
    // End the OTA operation; returns the esp_ota_end() result and disarms the guard
    // (ESP_ERR_INVALID_STATE if there is no operation to end)
    esp_err_t End()
      {
      if (!m_armed) return ESP_ERR_INVALID_STATE;
      m_armed = false;
      return esp_ota_end(m_handle);
      }
    // Give up ownership without ending the operation
    esp_ota_handle_t release()
      {
      m_armed = false;
      return m_handle;
      }

  public:
    esp_ota_handle_t get() const { return m_handle; }
    explicit operator bool() const { return m_armed; }

  protected:
    esp_ota_handle_t m_handle;
    bool m_armed;
  };

extern ovms_flashpartition_t ovms_partition_table_get_type(void);
extern std::string ovms_partition_table_get_type_string(ovms_flashpartition_t type);
extern bool ovms_partition_table_has_factory(void);
extern bool ovms_partition_table_isuptodate(void);

extern bool ovms_partition_table_list(OvmsWriter* writer);

extern bool ovms_partition_table_upgrade_autocont(OvmsWriter* writer);
extern bool ovms_partition_table_upgrade_store(OvmsWriter* writer);
extern bool ovms_partition_table_downgrade_store(OvmsWriter* writer);
extern bool ovms_partition_table_mount_store2(OvmsWriter* writer);
extern bool ovms_partition_table_unmount_store2(OvmsWriter* writer);
extern bool ovms_partition_table_copy_store(OvmsWriter* writer);
extern bool ovms_partition_table_migrate_store(OvmsWriter* writer);
extern bool ovms_partition_table_upgrade_factory(OvmsWriter* writer);
extern bool ovms_partition_table_upgrade_autocont(OvmsWriter* writer);

extern bool ovms_partition_table_rewrite(ovms_esp_partition_t* table, OvmsWriter* writer=NULL);
extern void ovms_partition_table_void_entry(ovms_esp_partition_t* entry);

extern bool ovms_partition_copy(const esp_partition_t *from, const esp_partition_t *to, OvmsWriter* writer);

#endif //#ifndef __OVMS_PARTITIONS_H__
