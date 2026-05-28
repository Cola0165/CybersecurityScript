import curl_cffi

# Notice the impersonate parameter
r = curl_cffi.get("https://tls.browserleaks.com/json", impersonate="chrome")

print(r.json())
# output: {..., "ja3n_hash": "aa56c057ad164ec4fdcb7a5a283be9fc", ...}
# the js3n fingerprint should be the same as target browser

# To keep using the latest browser version as `curl_cffi` updates,
# simply set impersonate="chrome" without specifying a version.
# Other similar values are: "safari" and "safari_ios"
# r = curl_cffi.get("https://tls.browserleaks.com/json", impersonate="chrome")

# # Use http/3 with impersonation
# r = curl_cffi.get(
#     "https://fp.impersonate.pro/api/http3",
#     http_version="v3",
#     impersonate="chrome"
# )

# # To pin a specific version, use version numbers together.
# r = curl_cffi.get("https://tls.browserleaks.com/json", impersonate="chrome124")

# # To impersonate other than browsers, bring your own ja3/akamai strings
# # See examples directory for details.
# r = curl_cffi.get("https://tls.browserleaks.com/json", ja3=..., akamai=...)

# # http/socks proxies are supported
# proxies = {"https": "http://localhost:3128"}
# r = curl_cffi.get("https://tls.browserleaks.com/json", impersonate="chrome", proxies=proxies)

# proxies = {"https": "socks://localhost:3128"}
# r = curl_cffi.get("https://tls.browserleaks.com/json", impersonate="chrome", proxies=proxies)