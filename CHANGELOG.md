# Changelog

## [0.8.0](https://github.com/Omnidim/omnidim-python-sdk/compare/0.7.1...0.8.0) (2026-12-11)


### Added

* Add ALL explicit parameters including background_track, voicemail, end_call to SDK ([faeda23](https://github.com/Omnidim/omnidim-python-sdk/commit/faeda238e6859ce25383374ef38ca9089da281aa))
* Add explicit parameters to Agent.create() based on Odoo API ([af6d013](https://github.com/Omnidim/omnidim-python-sdk/commit/af6d013229c86fd6fa199f152532e58490eefc32))
* add Simulation client and integrate with main Client class ([5f54db0](https://github.com/Omnidim/omnidim-python-sdk/commit/5f54db0f32546756728569444626abc66cabff0f))
* add workflow builder and post-call action methods ([#38](https://github.com/Omnidim/omnidim-python-sdk/issues/38)) ([4ea5db3](https://github.com/Omnidim/omnidim-python-sdk/commit/4ea5db3ce506577007802d2c4e413ec43ae660cf))
* **BulkCall:** add retry config and reschedule options to create_bul… ([eedb771](https://github.com/Omnidim/omnidim-python-sdk/commit/eedb771ea916d71e783fa1e65b69f5089d5393d0))
* **BulkCall:** add retry config and reschedule options to create_bulk_calls ([426717a](https://github.com/Omnidim/omnidim-python-sdk/commit/426717a5c24373ce33e6cc290d30a6cb19a00b9b))
* **Call:** add from_number_id parameter to dispatch_call ([f6b94f7](https://github.com/Omnidim/omnidim-python-sdk/commit/f6b94f7df9d0175b9d6a0564f1fb1a30363bbc72))
* **client:** add KnowledgeBase and PhoneNumber clients ([0ea55fa](https://github.com/Omnidim/omnidim-python-sdk/commit/0ea55fafff5d636a4bc3205f2eb99f271628e10d))
* **example:** add integrations and call log examples ([57188c0](https://github.com/Omnidim/omnidim-python-sdk/commit/57188c086e3bf281167fa3d98579b9edb5277158))
* extend BulkCall client with full campaign lifecycle ([858f701](https://github.com/Omnidim/omnidim-python-sdk/commit/858f70117b41cfd06b33bf6ecf59ad0c6430003b))
* initialize Omnidim SDK with client, setup, and documentation ([834a28e](https://github.com/Omnidim/omnidim-python-sdk/commit/834a28eb361b9fc1943ca46bc16a6ca88a076a3b))
* **Integrations:** add stop_listening and request_timeout to custom … ([0a7c3c1](https://github.com/Omnidim/omnidim-python-sdk/commit/0a7c3c155bb529da249cf6d7438d00d0c36603b8))
* **Integrations:** add stop_listening and request_timeout to custom API integration ([4a73ac2](https://github.com/Omnidim/omnidim-python-sdk/commit/4a73ac23df168b567e58e3e1e677158f7c6a552a))
* **mcp:** add MCP server support and update SDK for OmniDimension ([f19c5f5](https://github.com/Omnidim/omnidim-python-sdk/commit/f19c5f5a138470fb3c65d925ecf8d6eaefb69eb8))
* **providersAPI:** added back status field printing to the json helper ([3fd8e52](https://github.com/Omnidim/omnidim-python-sdk/commit/3fd8e5272f79bb46e00d1a25f182d56a236da29f))
* **providersAPI:** added examples of providers API ([69f0687](https://github.com/Omnidim/omnidim-python-sdk/commit/69f0687bfe3ec669a51c1935359bbea771a18c2a))
* **providersAPI:** added main providers module to SDK with separate readme ([5e084b7](https://github.com/Omnidim/omnidim-python-sdk/commit/5e084b7c3a7a14ddf38b0a46439a0d17be111cd4))
* **providersAPI:** added providers api to readme ([b625f8b](https://github.com/Omnidim/omnidim-python-sdk/commit/b625f8b0253bebdd7896bfcc42e014c2a2a673af))
* **providersAPI:** added providers to client ([3536374](https://github.com/Omnidim/omnidim-python-sdk/commit/353637486a4bed42d4eedd59132e01222ba46f30))
* **providersAPI:** printing the base url added back ([c0c7bc8](https://github.com/Omnidim/omnidim-python-sdk/commit/c0c7bc872c10ea87d2d65bb2181a9928d7ee1b61))
* **providersAPI:** reverted the url ([2c13b9c](https://github.com/Omnidim/omnidim-python-sdk/commit/2c13b9cfbfbc38b1c8440bfa3893c4b03f9d0e0d))


### Fixed

* bootstrap SDK release packaging tools ([2f84388](https://github.com/Omnidim/omnidim-python-sdk/commit/2f843881d56d11fbcbd884d5cbdf623c1d0ba4a8))
* **Call:** add validation for from_number_id type ([5e2977c](https://github.com/Omnidim/omnidim-python-sdk/commit/5e2977cdaaeba1ebb8205737e7aa7dfe51fb0b10))
* fixing import of APIError ([2b79fe4](https://github.com/Omnidim/omnidim-python-sdk/commit/2b79fe402c8727f035c45357c2acede787315e8b))
* fixing import of APIError ([38e9f2a](https://github.com/Omnidim/omnidim-python-sdk/commit/38e9f2afd6584218184af70b8a14beca087c846a))
* show the OmniDimension name and links on PyPI ([#54](https://github.com/Omnidim/omnidim-python-sdk/issues/54)) ([4d0c320](https://github.com/Omnidim/omnidim-python-sdk/commit/4d0c320c72a93de28e14eafb5a9b4bd4fa8c9574))
* validate manual releases against their tag ([903bd43](https://github.com/Omnidim/omnidim-python-sdk/commit/903bd43d2b6c796fb5c02d65ea8d77bc15524c52))

## [0.7.1](https://github.com/Omnidim/omnidim-python-sdk/compare/0.7.0...0.7.1) (2026-12-11)


### Fixed

* show the OmniDimension name and links on PyPI ([#54](https://github.com/Omnidim/omnidim-python-sdk/issues/54)) ([4d0c320](https://github.com/Omnidim/omnidim-python-sdk/commit/4d0c320c72a93de28e14eafb5a9b4bd4fa8c9574))
