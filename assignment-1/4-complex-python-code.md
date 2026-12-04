# Task 1.4 - Most Complex Python Code
 
**GitHub Link:** `Generative DNA Sequence Design` [DNA2.ipynb](https://github.com/ansu-032/Generating-and-designing-DNA/blob/main/DNA2.ipynb)

## Summary

In this task I am sharing `DNA2.ipynb` which is a tensorflow implementation of a WGAN-GP that generates 100 base pair long ‘human’ DNA sequence (`A,C,G,T`). It was trained on 4380 real sequences (one hot encoded as (`4380,100,4`)) and then the generator (`generator_model_2.h5`) was saved so that I could sample out 1000 sequences into the file called `generated_sequences.txt`.

## Why I Chose WGAN-GP and What Made It Tricky

Standard GANs tend to fall apart on one-hot encoded DNA because the binary cross-entropy discriminator becomes too sure too quickly when comparing the ‘crisp’ one-hot vector vs the probability output by the generator. This leads to the generator either not getting any useful gradients or just outputting the same sequence over and over again.

- I have tried using a `WGAN-GP` where the critic does not predict real/fake probablities (using a `sigmoid`) but instead ends with a `Dense(1)` layer giving an unbounded score. The aim is to try to make the score for reals go up and fakes go down whilst the generator tries to maximise the score from the critic.
- Wasserstein training still needs the slope of the critic’s function to be bounded (1-Lipschitz). Instead of using ‘weight clipping’ which seems to hurt the capacity of the network, I am now using `gradient_penalty()`, i.e., picking some random points along a line between the real/fake batch and then using another `tf.GradientTape` (`tape.watch(interpolated)` -> `tape.gradient(pred,interpolated)`) to push the gradient towards 1.0 (with `GP_WEIGHT`=10.0).
- Keras’s `.fit()` doesn’t really seem to like the idea of having nested 2nd order gradient tapes and asymmetric updates so I have written my own `@tf.function` called `train_step` that runs N_CRITIC=5 critic updates for each gen update (over 100 epochs, BATCH_SIZE=16).
- Both networks use `Adam(learning_rate=5e-5, beta_1=0.0, beta_2=0.9)`. The lack of first moment momentum seemed to help prevent the gradients getting ‘stale’ as the critic was changing all the time.

## Model Architecture

| Network | Layer Flow | Notes |
|---|---|---|
| Generator | `Input(100)` -> `Dense(6400, relu)` -> `Reshape(100, 64)` -> `BatchNorm` -> `Conv1D(64, k=7, relu)` -> `BatchNorm` -> `Conv1D(48, k=3, relu)` -> `Conv1D(4, k=1, softmax)` | Uses `k=7` and `k=3` 1D convolutions for local nucleotide patterns, ending in `1x1` conv + `softmax` so the output stays differentiable as `(batch, 100, 4)` probabilities. |
| Critic | `Input(100, 4)` -> `Conv1D(48, k=7, s=2)` -> `LeakyReLU(0.2)` -> `Conv1D(32, k=3, s=2)` -> `LeakyReLU(0.2)` -> `Flatten` -> `Dropout(0.2)` -> `Dense(1)` | Strided convolutions downsample `100 -> 50 -> 25`. I left `BatchNorm` out of the critic because batch-level statistics interfere with per-sample gradient penalties. |

```mermaid
flowchart TD
    Z["Noise z ~ N(0, 1), dim=100"] --> G["Generator (1D CNN + Softmax)"]
    G --> XF["Fake Batch (16 x 100 x 4)"]
    XR["Real Batch (16 x 100 x 4)"] --> MIX["Interpolated Sample (alpha * Real + (1 - alpha) * Fake)"]
    XF --> MIX

    XR --> D["Critic (1D CNN -> Dense(1))"]
    XF --> D
    MIX -->|"Nested tf.GradientTape"| GP["Gradient Penalty (GP_WEIGHT = 10.0)"]

    D -->|"5 updates / step"| DL["Critic Update"]
    GP --> DL
    DL -->|"Adam(5e-5, b1=0.0, b2=0.9)"| D

    D -->|"1 update / step"| GL["Generator Update"]
    GL -->|"Adam(5e-5, b1=0.0, b2=0.9)"| G
```

On the input side, `load_data()` parses sequence/class pairs with the regex `^([ACGTacgtN]+)\s*([0-9]+)$`, `clean_and_onehot` standardizes sequences to 100 bp, and `tf.data.Dataset.prefetch(tf.data.AUTOTUNE)` streams shuffled batches.

## Training Runs and Output Checks

Because this is a generative task, I tracked critic convergence and checked base distributions across 1,000 generated sequences instead of accuracy.

### Loss Over 100 Epochs

| Epoch | Critic Loss | Generator Loss | What Was Happening |
|---|---|---|---|
| 1 | `-0.7552` | `-1.1613` | Early separation between real DNA and random output |
| 2 | `-3.3963` | `-5.0979` | Critic pulls ahead quickly |
| 5 | `-0.9190` | `-6.9274` | Generator catches up; gap narrows |
| 10 | `-0.4546` | `-7.7498` | Training settles down |
| 95 | `-0.2571` | `-8.2091` | Steady state |
| 100 | `-0.2611` | `-8.2633` | Finished cleanly without collapse |

### Sample Outputs (`generated_sequences.txt`, decoded via `argmax`)

```text
Sample 1: ATGGATTGTTTTACTCTTGAGCCCCGCTTCCAGGGGCACGTGCTCCCCCCCCTGCGACTCCAGAAGATAGTCTCTGACAACCAGCTCCAGTCCATCCTGG
Sample 2: ATGGAAGCAACCTGCGGACGCCGGCCCGCCGTGTTGGTGCTGAGACCCCGGCGAGAAGCTCAGAAGATGTAGCGGAGGTGCCTGCGCAGCACGGGGCTTG
Sample 4: ATGGTGGTGACAGTGACAGAATATATACAGTTGAAATTTGGGGTGCCCTGTCTTGAGGATGTCTTGGGGCAACCTGCCAAGGCCAAATTACCAGATTCCC
Sample 5: ATGGACGGAACCGAAAGGTTCTCCAGGCTCAGGCCCGCGAAGCCGGTGTAGCATACTTAAAATGCCGACCTTGTCTTCAGTACCAATGTGAAAGAGACTC
```

### Position Frequency Matrix (1,000 Generated Sequences)

Looking at per-position base counts across all 1,000 samples, the generator picked up the `ATG` start codon in positions 1 to 3 on its own while keeping downstream positions varied:

| Position | `A` | `C` | `G` | `T` | Dominant Base |
|---|---|---|---|---|---|
| 1 | 0.893 | 0.032 | 0.045 | 0.030 | `A` |
| 2 | 0.044 | 0.039 | 0.044 | 0.873 | `T` |
| 3 | 0.016 | 0.040 | 0.898 | 0.046 | `G` |
| 4 | 0.214 | 0.164 | 0.453 | 0.169 | Mixed (`G`-rich) |
| 5-10 | 0.17-0.27 | 0.26-0.35 | 0.19-0.35 | 0.17-0.24 | Mixed distribution |

In the notebook I also compared real vs. generated frequency curves and `logomaker` sequence logos to verify that the overall positional composition matched the 4,380 training sequences.
