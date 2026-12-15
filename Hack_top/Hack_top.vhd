library IEEE;
use IEEE.STD_LOGIC_1164.ALL;
use IEEE.NUMERIC_STD.ALL;

library UNISIM;
use UNISIM.VComponents.all;

entity Hack_Top is
    Port (
        CLK100MHZ  : in  STD_LOGIC;
        CPU_RESETN : in  STD_LOGIC;
        BTNC       : in  STD_LOGIC;
        SW         : in  STD_LOGIC_VECTOR(3 downto 0);
        LED        : out STD_LOGIC_VECTOR(15 downto 0);
        AN         : out STD_LOGIC_VECTOR(7 downto 0);
        SEG        : out STD_LOGIC_VECTOR(6 downto 0);
        DP         : out STD_LOGIC
    );
end Hack_Top;

architecture Structural of Hack_Top is

  
    component clk_wiz_0
        port (
            clk_in1  : in  STD_LOGIC;
            clk_out1 : out STD_LOGIC;
            locked   : out STD_LOGIC
        );
    end component;

    -- Must match the clk_out1 frequency chosen in the wizard.
    constant CLK_HZ       : integer := 25_000_000;
    constant DEBOUNCE_MAX : integer := CLK_HZ / 50 - 1;   -- 20 ms
    constant SLOW_MAX     : integer := CLK_HZ / 10 - 1;   -- 0.1 s

    signal clk_sys    : STD_LOGIC;
    signal pll_locked : STD_LOGIC;

    signal CPU_CLK_RAW : STD_LOGIC;
    signal CPU_CLK     : STD_LOGIC;
    signal CPU_CE      : STD_LOGIC := '0';

    signal RESET : STD_LOGIC;

    signal INSTRUCTION : STD_LOGIC_VECTOR(15 downto 0);
    signal INM         : STD_LOGIC_VECTOR(15 downto 0);
    signal OUTM        : STD_LOGIC_VECTOR(15 downto 0);
    signal ADRM        : STD_LOGIC_VECTOR(15 downto 0);
    signal PCM         : STD_LOGIC_VECTOR(15 downto 0);
    signal WRITEM      : STD_LOGIC;

    signal RAM_ADDR : STD_LOGIC_VECTOR(13 downto 0);
    signal RAM_DOUT : STD_LOGIC_VECTOR(15 downto 0);
    signal RAM_WE   : STD_LOGIC;

    signal DEBUG_D_REG : STD_LOGIC_VECTOR(15 downto 0);
    signal DEBUG_ALU   : STD_LOGIC_VECTOR(15 downto 0);
    signal DEBUG_ALU_Y : STD_LOGIC_VECTOR(15 downto 0);

    signal DEBUG_DATA : STD_LOGIC_VECTOR(15 downto 0);

    type ROM_TYPE is array (0 to 32767)
        of STD_LOGIC_VECTOR(15 downto 0);

constant ROM : ROM_TYPE := (
    0 => x"000A", -- @10
    1 => x"EC10", -- D=A
    2 => x"0014", -- @20
    3 => x"E308", -- M=D
    4 => x"0064", -- @100
    5 => x"EC10", -- D=A
    6 => x"0006", -- @6
    7 => x"EA87", -- 0;JMP
    others => x"0000"
);

    signal slow_count : unsigned(23 downto 0) := (others => '0');
    signal slow_tick  : STD_LOGIC := '0';

    signal button_meta : STD_LOGIC := '0';
    signal button_sync : STD_LOGIC := '0';

    signal button_stable : STD_LOGIC := '0';
    signal step_pulse    : STD_LOGIC := '0';

    signal debounce_count : integer range 0 to DEBOUNCE_MAX := 0;

begin


    CLK_GEN : clk_wiz_0
        port map (
            clk_in1  => CLK100MHZ,
            clk_out1 => clk_sys,
            locked   => pll_locked
        );

    -- Hold the design in reset until the PLL is stable
    RESET <= (not CPU_RESETN) or (not pll_locked);

    CPU_CLK_RAW <= not clk_sys;

    CPU_CLOCK_BUFFER : BUFGCE
        generic map (
            CE_TYPE    => "SYNC",
            SIM_DEVICE => "7SERIES"
        )
        port map (
            I  => CPU_CLK_RAW,
            CE => CPU_CE,
            O  => CPU_CLK
        );

    ----------------------------------------------------------------
    -- BUTTON SYNCHRONIZER AND DEBOUNCER
    ----------------------------------------------------------------

    process(clk_sys)
    begin
        if rising_edge(clk_sys) then

            button_meta <= BTNC;
            button_sync <= button_meta;

            step_pulse <= '0';

            if RESET = '1' then
                button_stable <= '0';
                debounce_count <= 0;

            elsif button_sync = button_stable then
                debounce_count <= 0;

            elsif debounce_count = DEBOUNCE_MAX then

                button_stable <= button_sync;
                debounce_count <= 0;

                if button_sync = '1' then
                    step_pulse <= '1';
                end if;

            else
                debounce_count <= debounce_count + 1;
            end if;

        end if;
    end process;

    ----------------------------------------------------------------
    -- SLOW RUN GENERATOR: ONE TICK EVERY 0.1 SECONDS
    ----------------------------------------------------------------

    process(clk_sys)
    begin
        if rising_edge(clk_sys) then

            slow_tick <= '0';

            if RESET = '1' then
                slow_count <= (others => '0');

            elsif slow_count = SLOW_MAX then
                slow_count <= (others => '0');
                slow_tick <= '1';

            else
                slow_count <= slow_count + 1;
            end if;

        end if;
    end process;

    ----------------------------------------------------------------
    -- CPU CLOCK ENABLE
    ----------------------------------------------------------------

    process(clk_sys)
    begin
        if falling_edge(clk_sys) then

            if RESET = '1' then
                CPU_CE <= '1';

            elsif SW(0) = '1' then
                CPU_CE <= slow_tick;

            else
                CPU_CE <= step_pulse;
            end if;

        end if;
    end process;

    ----------------------------------------------------------------
    -- INSTRUCTION ROM
    ----------------------------------------------------------------

    process(clk_sys)
    begin
        if rising_edge(clk_sys) then
            INSTRUCTION <= ROM(
                to_integer(unsigned(PCM(14 downto 0)))
            );
        end if;
    end process;

    ----------------------------------------------------------------
    -- DATA RAM
    ----------------------------------------------------------------

    RAM_ADDR <= ADRM(13 downto 0);

    -- Write RAM only during the one clk_sys cycle in which the CPU is
    -- actually being ticked (CPU_CE high), never while it is paused.
    RAM_WE <= WRITEM
              when (ADRM(15 downto 14) = "00"
                    and CPU_CE = '1'
                    and RESET = '0')
              else '0';

    RAM1 : entity work.RAM_16k_x16
        port map (
            CLK  => clk_sys,
            WE   => RAM_WE,
            addr => RAM_ADDR,
            din  => OUTM,
            dout => RAM_DOUT
        );

    INM <= RAM_DOUT
           when ADRM(15 downto 14) = "00"
           else (others => '0');

    ----------------------------------------------------------------
    -- HACK CPU
    ----------------------------------------------------------------

    CPU1 : entity work.Hack_cpu
        port map (
            INSTRUCTION  => INSTRUCTION,
            INM          => INM,
            RESET        => RESET,
            OUTM         => OUTM,
            WRITEM       => WRITEM,
            ADRM         => ADRM,
            PCM          => PCM,
            CLK          => CPU_CLK,
            DEBUG_D_REG  => DEBUG_D_REG,
            DEBUG_ALU    => DEBUG_ALU,
            DEBUG_LOAD_D => open,
            DEBUG_ALU_Y  => DEBUG_ALU_Y
        );

    ----------------------------------------------------------------
    -- DEBUG MULTIPLEXER
    ----------------------------------------------------------------

    process(SW, PCM, INSTRUCTION, DEBUG_ALU,
            DEBUG_D_REG, ADRM, OUTM, INM, DEBUG_ALU_Y)
    begin

        case SW(3 downto 1) is

            when "000" =>
                DEBUG_DATA <= PCM;

            when "001" =>
                DEBUG_DATA <= INSTRUCTION;

            when "010" =>
                DEBUG_DATA <= DEBUG_ALU;

            when "011" =>
                DEBUG_DATA <= DEBUG_D_REG;

            when "100" =>
                DEBUG_DATA <= ADRM;

            when "101" =>
                DEBUG_DATA <= OUTM;

            when "110" =>
                DEBUG_DATA <= INM;

            when others =>
                DEBUG_DATA <= DEBUG_ALU_Y;

        end case;

    end process;

 

    LED <= DEBUG_DATA;

    ----------------------------------------------------------------
    -- DECIMAL SEVEN SEGMENT DISPLAY
    ----------------------------------------------------------------

    DISPLAY_UNIT : entity work.Seven_Segment_Display
        port map (
            CLK   => clk_sys,
            VALUE => DEBUG_DATA,
            AN    => AN,
            SEG   => SEG,
            DP    => DP
        );

end Structural;