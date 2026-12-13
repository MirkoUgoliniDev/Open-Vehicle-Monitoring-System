/*
;    Project:       Open Vehicle Monitor System
;    Date:          4th December 2026
;
;    Changes:
;    1.0  Initial release
;
;    (C) 2011       Michael Stegen / Stegen Electronics
;    (C) 2011-2017  Mark Webb-Johnson
;    (C) 2011        Sonny Chen @ EPRO/DX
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

#ifndef __OVMS_RAII_H__
#define __OVMS_RAII_H__

/**
 * RAII guards for C resources: each guard owns one resource and releases it in its
 * destructor, so early returns and error branches cannot leak it.
 *
 * The firmware is built without exceptions: these guards are about early returns,
 * not about stack unwinding. Note that Duktape leaves on errors by longjmp(), which
 * skips destructors: close a guard (inner scope) before any duk_* call that may fail.
 *
 * All guards are a single pointer on the stack, non copyable, movable, with an
 * idempotent release. None of them allocates memory by itself.
 *
 * For mutexes use OvmsMutexLock / OvmsRecMutexLock (ovms_mutex.h).
 */

#include <stdio.h>
#include <stdlib.h>
#include <dirent.h>

/**
 * OvmsFile: owner of a stdio FILE*.
 *
 *   OvmsFile f(fopen(path, "r"));
 *   if (!f) return false;
 *   fread(buf, 1, len, f);    // implicit conversion to FILE*
 *
 * Where the result of fclose() matters (data written), call Close() explicitly and
 * check it; the destructor is the safety net for the other exits.
 */
class OvmsFile
  {
  public:
    OvmsFile() : m_file(NULL) {}
    explicit OvmsFile(FILE* file) : m_file(file) {}
    OvmsFile(const OvmsFile& src) = delete; // copying not allowed
    OvmsFile& operator=(const OvmsFile& src) = delete;
    OvmsFile(OvmsFile&& src) : m_file(src.m_file) { src.m_file = NULL; }
    ~OvmsFile() { Close(); }

  public:
    // Close the file (if open); returns the fclose() result, 0 if not open
    int Close()
      {
      int res = 0;
      if (m_file)
        {
        res = fclose(m_file);
        m_file = NULL;
        }
      return res;
      }
    // Close the current file (if any) and take ownership of another one
    void reset(FILE* file = NULL)
      {
      if (file == m_file) return; // already owned: closing it here would leave a dangling handle
      Close();
      m_file = file;
      }
    // Give up ownership without closing (ownership passed to a callee / another object)
    FILE* release()
      {
      FILE* file = m_file;
      m_file = NULL;
      return file;
      }

  public:
    FILE* get() const { return m_file; }
    bool IsOpen() const { return m_file != NULL; }
    explicit operator bool() const { return m_file != NULL; }
    operator FILE*() const { return m_file; }

  protected:
    FILE* m_file;
  };

/**
 * OvmsDir: owner of a DIR* from opendir().
 */
class OvmsDir
  {
  public:
    OvmsDir() : m_dir(NULL) {}
    explicit OvmsDir(DIR* dir) : m_dir(dir) {}
    OvmsDir(const OvmsDir& src) = delete; // copying not allowed
    OvmsDir& operator=(const OvmsDir& src) = delete;
    OvmsDir(OvmsDir&& src) : m_dir(src.m_dir) { src.m_dir = NULL; }
    ~OvmsDir() { Close(); }

  public:
    // Close the directory (if open); returns the closedir() result, 0 if not open
    int Close()
      {
      int res = 0;
      if (m_dir)
        {
        res = closedir(m_dir);
        m_dir = NULL;
        }
      return res;
      }
    void reset(DIR* dir = NULL)
      {
      if (dir == m_dir) return; // already owned: closing it here would leave a dangling handle
      Close();
      m_dir = dir;
      }
    DIR* release()
      {
      DIR* dir = m_dir;
      m_dir = NULL;
      return dir;
      }

  public:
    DIR* get() const { return m_dir; }
    bool IsOpen() const { return m_dir != NULL; }
    explicit operator bool() const { return m_dir != NULL; }
    operator DIR*() const { return m_dir; }

  protected:
    DIR* m_dir;
  };

/**
 * OvmsMallocPtr<T>: owner of memory that is released by free().
 *
 * This covers malloc(), calloc(), realloc(), strdup(), asprintf() / vasprintf(),
 * ExternalRamMalloc(), InternalRamMalloc() and heap_caps_malloc(). The caller picks
 * the allocator (internal RAM / SPIRAM), the guard only frees.
 *
 *   OvmsMallocPtr<char> buf((char*) ExternalRamMalloc(size));
 *   if (!buf) return false;
 *
 *   OvmsMallocPtr<char> text;
 *   if (vasprintf(text.out(), fmt, args) < 0) return -1;
 *
 * Not for objects created by new / new[] (use std::unique_ptr), and not for objects
 * needing a destructor call.
 */
template <typename T>
class OvmsMallocPtr
  {
  public:
    OvmsMallocPtr() : m_ptr(NULL) {}
    explicit OvmsMallocPtr(T* ptr) : m_ptr(ptr) {}
    OvmsMallocPtr(const OvmsMallocPtr& src) = delete; // copying not allowed
    OvmsMallocPtr& operator=(const OvmsMallocPtr& src) = delete;
    OvmsMallocPtr(OvmsMallocPtr&& src) : m_ptr(src.m_ptr) { src.m_ptr = NULL; }
    ~OvmsMallocPtr() { reset(); }

  public:
    // Free the current memory (if any) and take ownership of another block
    void reset(T* ptr = NULL)
      {
      if (ptr == m_ptr) return; // already owned: freeing it here would leave a dangling pointer
      if (m_ptr)
        free((void*) m_ptr);
      m_ptr = ptr;
      }
    // Give up ownership without freeing (ownership passed to a queue / another task)
    T* release()
      {
      T* ptr = m_ptr;
      m_ptr = NULL;
      return ptr;
      }
    // Free the current memory and return the address of the pointer, for functions
    // allocating into an out parameter (vasprintf, FormatHexDump…)
    T** out()
      {
      reset();
      return &m_ptr;
      }

  public:
    T* get() const { return m_ptr; }
    explicit operator bool() const { return m_ptr != NULL; }
    operator T*() const { return m_ptr; }
    T* operator->() const { return m_ptr; }

  protected:
    T* m_ptr;
  };

#endif //#ifndef __OVMS_RAII_H__
