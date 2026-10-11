# NAND2TETRIS: Digital Logic Design and Computer Architecture

A modular implementation of digital logic and computer architecture concepts based on *The Elements of Computing Systems: Building a Modern Computer from First Principles* by Noam Nisan and Shimon Schocken.


## 1. Overview

This repository contains implementations of digital logic circuits, combinational and sequential hardware modules, processor-related components, testbenches, and software tools.

The project follows a bottom-up approach to understanding computer systems. It begins with fundamental Boolean logic and progresses towards more complex hardware structures used in arithmetic computation, data storage, and processor design. It also explores the software layers involved in translating instructions into lower-level representations.

The primary focus is on understanding the functionality, structural composition, and interaction of individual modules within a digital system.

## 2. Project Scope

The repository is organized into the following areas:

- **Digital Logic:** Implementation of fundamental logic gates and Boolean functions.
- **Combinational Circuits:** Design of circuits whose outputs depend on their current inputs.
- **Sequential Circuits:** Study and implementation of clocked logic and state-holding elements.
- **CPU Design:** Exploration of processor components, datapath organization, and instruction execution.
- **Hardware Verification:** Simulation and testing of hardware modules using testbenches and waveform analysis.
- **Software Components:** Assembly-related work and virtual machine translation.

Each area addresses a different abstraction level in digital system design.


## 3. Hardware Modules

### 3.1 Logic Gates and Boolean Logic

**Directories:** `GATES/`, `Boolean_logic/`

Logic gates implement Boolean functions and serve as the basic building blocks of digital circuits.

This section establishes the foundation for understanding how digital hardware processes binary information. By implementing elementary logic operations, the project demonstrates how simple circuits can be interconnected to construct more complex functions.

The purpose of this section is to establish the relationship between Boolean expressions and their hardware implementations. These fundamental operations are subsequently used to build arithmetic circuits, multiplexers, control logic, and other digital components.

### 3.2 Combinational Circuits

**Directory:** `Combinational_blocks/`

Combinational circuits generate outputs based on their present input values. They do not retain state between input changes.

This section extends the fundamental logic operations into larger functional blocks that perform computation and control data movement. Instead of implementing each operation as an isolated circuit, the components can be composed hierarchically to create more complex hardware structures.

The purpose of this section is to understand how individual logic functions are organized into useful computational units. These units form the basis of processor datapaths, where data must be selected, transformed, and processed according to the operation being performed.

### 3.3 Sequential Circuits

**Directory:** `Sequential_logic/`

Sequential circuits maintain state and use stored information to determine their behaviour. Clocked sequential circuits update their state according to their clocking and control conditions.

This section introduces the hardware mechanisms required to retain information over time. Unlike combinational circuits, sequential components allow a digital system to maintain values across clock cycles and update them in response to specified conditions.

The purpose of this section is to understand how state is represented and maintained in hardware. These principles are essential for constructing registers, memory structures, and processor components that depend on previously stored data.

### 3.4 CPU Architecture

**Directory:** `CPU/`

This section explores processor organization and the interaction between hardware components involved in instruction execution.

A processor coordinates its datapath, control logic, registers, and computational units to perform the operations specified by an instruction. Its functionality depends not only on the individual components but also on how data and control signals move between them.

The purpose of this section is to connect the concepts developed in digital logic and sequential circuit design to a larger processing system. It provides a basis for understanding how instructions are processed, how computational operations are performed, and how the internal state of a processor changes during execution.

## 4. Hardware Verification

**Directories:** `Testbenches/`, `COCOTB/ALU/`

Hardware verification is used to check whether an implementation behaves according to its functional specification.

The repository includes testbench-related work and a directory for Cocotb-based ALU verification.

The purpose of this section is to establish the correctness of hardware modules independently before they are integrated into larger systems. By applying input stimuli and checking the resulting outputs, verification helps identify functional errors and unexpected behaviour during development.

HDL testbenches allow hardware behaviour to be evaluated through simulation, while waveform inspection provides visibility into signal transitions and timing relationships. Cocotb extends this approach by allowing verification logic to be written in Python and used to test supported HDL designs.

## 5. Software Components

### 5.1 Assembly

**Directory:** `assembly/`

Assembly language represents processor operations using symbolic instructions. It provides a lower-level view of program execution and the operations supported by an instruction set.

The purpose of this section is to connect program instructions with the operations performed by the underlying hardware. Studying assembly provides insight into how computational tasks, memory operations, and program control flow are represented at a level closer to processor execution.

### 5.2 Virtual Machine Translator

**Directory:** `VM_translator/`

A virtual machine translator converts commands from an intermediate instruction representation into lower-level instructions, such as assembly instructions.

The purpose of this section is to understand how an abstract computational model is translated into instructions that can be handled by a target execution environment. It demonstrates the relationship between an intermediate representation and lower-level program operations.

This component complements the hardware work by exploring the software transformations that occur above the machine-level instruction interface.

## 6. Repository Structure

```text
NAND2TETRIS/
├── GATES/
├── Boolean_logic/
├── Combinational_blocks/
├── Sequential_logic/
├── CPU/
├── Testbenches/
├── COCOTB/
│   └── ALU/
├── assembly/
├── VM_translator/
└── README.md
```

Each directory groups related design or verification work, making it easier to navigate the repository and understand the organization of its hardware and software components.

## 7. Tools and Technologies

| Technology | Application |
|---|---|
| VHDL | Hardware description and structural digital design |
| Vivado | VHDl compilation and simulation |
| Cocotb | Python-based hardware verification |
| Python | Software tooling and verification scripts |
| Vivado | HDL development and digital design tools |

These tools support the development, simulation, and analysis of digital hardware, along with the implementation and testing of associated software components.

## 8. Reference

Nisan, Noam, and Shimon Schocken. *The Elements of Computing Systems: Building a Modern Computer from First Principles.*

Official website: https://www.nand2tetris.org/
