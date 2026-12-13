/*
;    Project:       Open Vehicle Monitor System
;    Date:          14th March 2017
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

#include "ovms_log.h"
static const char *TAG = "esp32adc";

#include "esp32adc.h"

esp32adc::esp32adc(const char* name, adc_channel_t channel, adc_bitwidth_t width, adc_atten_t attn)
  : pcp(name)
  {
  m_channel = channel;
  m_width = width;
  m_attn = attn;

  m_handle = NULL;

  // ADC oneshot driver on ADC1 (the only unit usable while Wifi is active):
  adc_oneshot_unit_init_cfg_t unit_cfg = {};
  unit_cfg.unit_id = ADC_UNIT_1;
  unit_cfg.ulp_mode = ADC_ULP_MODE_DISABLE;
  esp_err_t err = adc_oneshot_new_unit(&unit_cfg, &m_handle);
  if (err != ESP_OK)
    {
    ESP_LOGE(TAG, "ADC1 unit init failed: %s", esp_err_to_name(err));
    m_handle = NULL;
    return;
    }

  adc_oneshot_chan_cfg_t chan_cfg = {};
  chan_cfg.atten = attn;
  chan_cfg.bitwidth = width;
  err = adc_oneshot_config_channel(m_handle, channel, &chan_cfg);
  if (err != ESP_OK)
    ESP_LOGE(TAG, "ADC1 channel %d config failed: %s", (int)channel, esp_err_to_name(err));
  }

esp32adc::~esp32adc()
  {
  if (m_handle)
    adc_oneshot_del_unit(m_handle);
  }

/**
 * read: get a raw ADC reading (thread safe)
 *  Returns 0 if the ADC is not available or the conversion failed.
 */
int esp32adc::read()
  {
  int raw = 0;
  if (!m_handle || adc_oneshot_read(m_handle, m_channel, &raw) != ESP_OK)
    return 0;
  return raw;
  }
