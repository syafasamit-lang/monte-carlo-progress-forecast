import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.title("Monte Carlo Project Completion Forecast")

st.subheader("Key in 24 Months of Actual Monthly Progress. Created by Noor Shafawani Samit")

# Create empty 24-month table
progress_df = pd.DataFrame({
    "Month": [f"Month {i}" for i in range(1, 25)],
    "Cumulative Physical Progress (%)": [0.0] * 24
})

# Editable table for user input
edited_df = st.data_editor(
    progress_df,
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Cumulative Physical Progress (%)": st.column_config.NumberColumn(
    "Cumulative Physical Progress (%)",
            min_value=0.0,
            max_value=100.0,
            step=0.01,
            format="%.2f"
        )
    }
)

current_progress = st.number_input(
    "Current Physical Progress (%)",
    min_value=0.0,
    max_value=100.0,
    value=0.0,
    step=0.01
)

iterations = st.number_input(
    "Number of Monte Carlo Iterations",
    min_value=1000,
    max_value=100000,
    value=10000,
    step=1000
)

# ============================================================
# 3. CALCULATE MONTHLY INCREMENT, AVERAGE AND STANDARD DEVIATION
# ============================================================

# Keyed-in data is cumulative physical progress
cumulative_progress = edited_df["Cumulative Physical Progress (%)"].astype(float)

# Calculate monthly increment from cumulative data
monthly_increment = cumulative_progress.diff()

# Remove the first blank value
valid_progress = monthly_increment.dropna()

# Optional: remove negative progress values if any
valid_progress = valid_progress[valid_progress >= 0]

if len(valid_progress) > 1:

    # Calculate average monthly increment
    average_increment = valid_progress.mean()


    # Calculate standard deviation based on monthly increment data
    standard_deviation = valid_progress.std()

    st.subheader("Historical Progress Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Monthly Increments Calculated",
        f"{len(valid_progress)}"
    )

    col2.metric(
        "Average Monthly Increment",
        f"{average_increment:.2f}%"
    )

    col3.metric(
        "Standard Deviation",
        f"{standard_deviation:.2f}"
    )

else:
    st.info("Please key in at least 2 months of cumulative physical progress data.")


# ============================================================
# 4. RUN MONTE CARLO SIMULATION
# ============================================================

if st.button("Run Monte Carlo Simulation"):

    if len(valid_progress) < 2:
        st.error("Please enter at least 2 valid monthly progress values before running the simulation.")

    elif current_progress >= 100:
        st.warning("The project is already at 100% progress.")

    else:
        remaining_progress = 100 - current_progress
        completion_months = []

        # Run simulation based on selected number of iterations
        for _ in range(int(iterations)):
            cumulative_simulated_progress = 0
            months_needed = 0

            # Continue simulating until remaining progress is achieved
            while cumulative_simulated_progress < remaining_progress:
                simulated_monthly_increment = np.random.normal(
                    loc=average_increment,
                    scale=standard_deviation
                )

                # Prevent negative progress
                simulated_monthly_increment = max(0, simulated_monthly_increment)

                cumulative_simulated_progress += simulated_monthly_increment
                months_needed += 1

                # Safety stop to avoid endless loops if data is very low
                if months_needed > 240:
                    break

            completion_months.append(months_needed)

        completion_months = np.array(completion_months)


        # ============================================================
        # 5. DISPLAY MONTE CARLO RESULTS
        # ============================================================

        p50 = np.percentile(completion_months, 50)
        p80 = np.percentile(completion_months, 80)
        p90 = np.percentile(completion_months, 90)

        probability_12_months = np.mean(completion_months <= 12) * 100
        probability_24_months = np.mean(completion_months <= 24) * 100

        st.subheader("Monte Carlo Forecast Results")

        col1, col2, col3 = st.columns(3)

        col1.metric("P50 Completion Forecast", f"{p50:.0f} months")
        col2.metric("P80 Completion Forecast", f"{p80:.0f} months")
        col3.metric("P90 Completion Forecast", f"{p90:.0f} months")

        st.markdown("### Probability of Completion")

        prob_col1, prob_col2 = st.columns(2)

        prob_col1.metric(
            "Completion within 12 Months",
            f"{probability_12_months:.2f}%"
        )

        prob_col2.metric(
            "Completion within 24 Months",
            f"{probability_24_months:.2f}%"
        )


        # Results summary table
        results_df = pd.DataFrame({
            "Indicator": [
                "Current Physical Progress",
                "Remaining Progress",
                "Average Monthly Increment",
                "Standard Deviation",
                "P50 Forecast",
                "P80 Forecast",
                "P90 Forecast",
                "Probability of Completion within 12 Months",
                "Probability of Completion within 24 Months"
            ],
            "Result": [
                f"{current_progress:.2f}%",
                f"{remaining_progress:.2f}%",
                f"{average_increment:.2f}%",
                f"{standard_deviation:.2f}",
                f"{p50:.0f} months",
                f"{p80:.0f} months",
                f"{p90:.0f} months",
                f"{probability_12_months:.2f}%",
                f"{probability_24_months:.2f}%"
            ]
        })

        st.markdown("### Monte Carlo Summary Table")
        st.dataframe(results_df, hide_index=True, use_container_width=True)


        # Distribution graph
        st.markdown("### Completion Duration Distribution")

        fig, ax = plt.subplots()
        ax.hist(completion_months, bins=30, edgecolor="black")
        ax.axvline(p50, linestyle="--", label=f"P50 = {p50:.0f} months")
        ax.axvline(p80, linestyle="--", label=f"P80 = {p80:.0f} months")
        ax.axvline(p90, linestyle="--", label=f"P90 = {p90:.0f} months")

        ax.set_xlabel("Months Required to Complete")
        ax.set_ylabel("Frequency")
        ax.set_title("Monte Carlo Simulation Completion Forecast")
        ax.legend()

        st.pyplot(fig)

        # ============================================================
        # WRITTEN SUMMARY OF MONTE CARLO RESULTS
        # ============================================================

        # ============================================================
        # STANDARD DEVIATION ANALYSIS BASED ON CALCULATED DATA
        # ============================================================

        st.subheader("Standard Deviation Analysis")

        # Use values already calculated from 24-month progress data
        mean_increment = average_increment
        std_dev = standard_deviation
        months_data = 24

        # ---------------------------------------------------
        # STANDARD DEVIATION RANGE CALCULATIONS
        # ---------------------------------------------------
        minus_1sd = mean_increment - std_dev
        plus_1sd = mean_increment + std_dev

        minus_2sd = mean_increment - (2 * std_dev)
        plus_2sd = mean_increment + (2 * std_dev)

        minus_3sd = mean_increment - (3 * std_dev)
        plus_3sd = mean_increment + (3 * std_dev)

        # ---------------------------------------------------
        # STANDARD DEVIATION RANGE TABLE
        # ---------------------------------------------------
        st.markdown("### Standard Deviation Range Table")

        sd_table = pd.DataFrame({
            "Range": [
                "Mean",
                "-1 Standard Deviation",
                "+1 Standard Deviation",
                "-2 Standard Deviations",
                "+2 Standard Deviations",
                "-3 Standard Deviations",
                "+3 Standard Deviations"
            ],
            "Formula": [
                "Mean",
                "Mean - 1(SD)",
                "Mean + 1(SD)",
                "Mean - 2(SD)",
                "Mean + 2(SD)",
                "Mean - 3(SD)",
                "Mean + 3(SD)"
            ],
            "Calculated Value (%)": [
                mean_increment,
                minus_1sd,
                plus_1sd,
                minus_2sd,
                plus_2sd,
                minus_3sd,
                plus_3sd
            ]
        })

        sd_table["Calculated Value (%)"] = sd_table["Calculated Value (%)"].map(
            lambda x: f"{x:.2f}%"
        )

        st.dataframe(sd_table, use_container_width=True, hide_index=True)

        # ---------------------------------------------------
        # STANDARD DEVIATION DISTRIBUTION GRAPH
        # ---------------------------------------------------
        st.markdown("### Standard Deviation Distribution Graph")

        if std_dev > 0:
            x = np.linspace(
                mean_increment - 4 * std_dev,
                mean_increment + 4 * std_dev,
                500
            )

            y = (1 / (std_dev * np.sqrt(2 * np.pi))) * np.exp(
                -0.5 * ((x - mean_increment) / std_dev) ** 2
            )

            fig_sd, ax_sd = plt.subplots(figsize=(12, 6))

            # Fixed axis limits for comparison across WPs
            ax_sd.set_xlim(-10, 10)
            ax_sd.set_ylim(0, 0.6)

            ax_sd.plot(x, y, linewidth=2, label="Distribution Curve")

            # Shade ±1 SD
            ax_sd.fill_between(
                x, y,
                where=(x >= minus_1sd) & (x <= plus_1sd),
                alpha=0.35,
                label="±1 Standard Deviation"
            )

            # Shade ±2 SD
            ax_sd.fill_between(
                x, y,
                where=((x >= minus_2sd) & (x < minus_1sd)) |
                      ((x > plus_1sd) & (x <= plus_2sd)),
                alpha=0.20,
                label="±2 Standard Deviations"
            )

            # Mean and SD lines
            ax_sd.axvline(
                mean_increment,
                linestyle="--",
                linewidth=2,
                label=f"Mean = {mean_increment:.2f}%"
            )

            ax_sd.axvline(
                minus_1sd,
                linestyle="--",
                linewidth=1.5,
                label=f"-1 SD = {minus_1sd:.2f}%"
            )

            ax_sd.axvline(
                plus_1sd,
                linestyle="--",
                linewidth=1.5,
                label=f"+1 SD = {plus_1sd:.2f}%"
            )

            ax_sd.axvline(
                minus_2sd,
                linestyle=":",
                linewidth=1.5,
                label=f"-2 SD = {minus_2sd:.2f}%"
            )

            ax_sd.axvline(
                plus_2sd,
                linestyle=":",
                linewidth=1.5,
                label=f"+2 SD = {plus_2sd:.2f}%"
            )

            ax_sd.set_title(
                f"Standard Deviation Distribution of Monthly Progress Increment\n"
                f"Based on {months_data} Months Historical Data"
            )

            ax_sd.set_xlabel("Monthly Progress Increment (%)")
            ax_sd.set_ylabel("Probability Density")
            ax_sd.grid(alpha=0.3)
            ax_sd.legend(fontsize=9)

            st.pyplot(fig_sd)

        else:
            st.warning(
                "The standard deviation is 0.00%, which means all historical monthly increments are identical. "
                "A distribution curve cannot be meaningfully generated."
            )

        # ---------------------------------------------------
        # AUTO-GENERATED INTERPRETATION
        # ---------------------------------------------------
        st.markdown("### Standard Deviation Interpretation")

        interpretation = f"""
        Based on the **{months_data}-month historical physical progress data**, the average monthly increment is 
        **{mean_increment:.2f}%**, with a standard deviation of **{std_dev:.2f}%**.

        The **±1 standard deviation range** falls between **{minus_1sd:.2f}%** and 
        **{plus_1sd:.2f}%**, indicating the typical variation of monthly physical progress around the average.

        A higher standard deviation reflects greater fluctuation in monthly progress performance, while a lower 
        standard deviation indicates more stable and consistent progress. This variability is used as an important 
        input in the Monte Carlo simulation to forecast the possible completion duration of the project.
        """

        st.info(interpretation)

        st.markdown("### Summary of Monte Carlo Forecast")

        st.markdown(f"""
        Based on the **24 months of historical physical progress data**, the project recorded an 
        **average monthly increment of {average_increment:.2f}%**, with a **standard deviation of {standard_deviation:.2f}%**. 
        This indicates the average rate of progress achieved and the degree of fluctuation in monthly performance.

        Using **{int(iterations):,} Monte Carlo simulation iterations**, the analysis forecasts that the remaining 
        **{remaining_progress:.2f}%** of works may be completed within the following durations:

        - **P50:** approximately **{p50:.0f} months**
        - **P80:** approximately **{p80:.0f} months**
        - **P90:** approximately **{p90:.0f} months**

        The simulation also indicates a **{probability_12_months:.2f}% probability** of completion within 
        **12 months**, and a **{probability_24_months:.2f}% probability** of completion within **24 months**.

        The **P50 forecast** represents a moderate completion scenario, while **P80 and P90** provide more 
        conservative estimates with higher confidence levels. These results may be used as a quantitative basis 
        to assess the likelihood of project completion and to support risk-based decision-making.
        """)

