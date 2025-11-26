# Binary Order Entry Code Generator (Mabest Amin)

This project implements a modern, extensible code generator for Binary Order Entry (BOE) protocol messages. The generator translates a structured YAML description of an exchange protocol into optimized C++ message types, encoder/decoder utilities, and a thin streaming façade suitable for low-latency trading infrastructure prototyping.

## Highlights

- 🚀 **Protocol-driven workflow** – Define fields, constraints, and message layouts in YAML and regenerate whenever specs evolve.
- 🧩 **Modular schema model** – Python dataclasses capture the protocol semantics (field types, constraints, repeating groups, parameter groups, etc.).
- 🛠️ **Template-backed output** – Jinja2 templates emit self-contained C++ headers plus a sample test harness to validate payload round-trips.
- 🔍 **Schema validation** – Early validation catches inconsistent constraints or invalid references before code emission.
- 🧪 **Regression ready** – Pytest coverage exercises schema parsing and a miniature end-to-end render using the included sample spec.

## Getting Started

1. **Install dependencies**

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -e .
   ```

2. **Inspect the sample specification**

   ```bash
   cat specs/cboe_boe_sample.yaml
   ```

3. **Generate a codec**

   Preview the generated artifacts without writing to disk:

   ```bash
   python generate_codec.py --config specs/cboe_boe_sample.yaml --out build/codecs --preview
   ```

   Emit the files to disk:

   ```bash
   python generate_codec.py --config specs/cboe_boe_sample.yaml --out build/codecs
   ```

   Output files land under `build/codecs/C1/BOE/2_12_70/` by default. Adjust the exchange, protocol, or version in the YAML file to target other variants.

4. **Compile the generated C++ example**

   ```bash
   cd build/codecs/C1/BOE/2_12_70/
   g++ -std=c++20 -O3 test.cpp -o test.out
   ./test.out samples/LoginRequest.bin
   ```

## Project Layout

```
├── README.md
├── pyproject.toml
├── generate_codec.py
├── specs/
│   └── cboe_boe_sample.yaml
├── src/
│   └── boe_codegen/
│       ├── __init__.py
│       ├── cli.py
│       ├── config_loader.py
│       ├── generator.py
│       ├── schema.py
│       ├── renderer.py
│       └── templates/
│           ├── boe_decoder.hpp.j2
│           ├── boe_encoder.hpp.j2
│           ├── boe_messages.hpp.j2
│           ├── boe_stream.hpp.j2
│           └── test.cpp.j2
├── tests/
│   ├── __init__.py
│   ├── test_schema_loader.py
│   └── test_renderer_smoke.py
└── build/ (generated output)
```

## Advanced Usage

- `--force` overwrites existing output when re-generating a codec.
- `--create` switches from preview to materializing files on disk.
- `--filter-message` generates assets for a subset of message names (useful for incremental work).

## Credits

Crafted with care by **Mabest Amin**.

## Disclaimer

The included BOE sample specification is illustrative and omits proprietary exchange details. Tailor field definitions and payload samples to match the exact production environment you target.
