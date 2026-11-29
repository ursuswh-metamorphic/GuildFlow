// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;
import {SettlementTestBase, VmSettlement, AdversarialAsset} from "./SettlementTestBase.sol";
import {MilestoneEscrow} from "../src/MilestoneEscrow.sol";
import {EvidenceRegistry} from "../src/EvidenceRegistry.sol";
import {ProtocolCodec} from "../src/ProtocolCodec.sol";

contract SettlementHandler {
    VmSettlement constant vm =
        VmSettlement(address(uint160(uint256(keccak256("hevm cheat code")))));
    MilestoneEscrow public escrow;
    EvidenceRegistry public evidence;
    AdversarialAsset public asset;
    bytes32 public project;
    bytes32 constant M1 = bytes32(uint256(1));
    bytes32 constant ROOT = keccak256("synthetic evidence");
    address public client;
    address public resolver;
    address[] private members;
    uint256 public invalidAuthorization;
    uint256 public terminalRewrites;

    constructor(
        MilestoneEscrow e,
        EvidenceRegistry r,
        AdversarialAsset t,
        bytes32 p,
        address c,
        address resolver_,
        address[] memory payees
    ) {
        escrow = e;
        evidence = r;
        asset = t;
        project = p;
        client = c;
        resolver = resolver_;
        members = payees;
    }

    function step(uint8 action, uint8 index, uint8 actor, uint32 elapsed, uint32 award) external {
        if (elapsed % 4 == 0) vm.warp(block.timestamp + elapsed % 200);
        address payee = members[index % 3];
        address sender = actor % 5 == 0
            ? client
            : actor % 5 == 1
                ? resolver
                : actor % 5 == 2
                    ? address(0x7777)
                    : actor % 5 == 3 ? payee : members[(uint256(index) + 1) % 3];
        MilestoneEscrow.Tranche memory beforeState = escrow.getTranche(project, M1, payee);
        bytes memory data;
        bool privileged = true;
        uint8 choice = action % 6;
        if (choice == 0) {
            vm.prank(payee);
            evidence.anchor(project, M1, payee, ROOT);
            data = abi.encodeCall(escrow.submit, (project, M1, ROOT));
            privileged = sender == members[0] || sender == members[1] || sender == members[2];
        } else if (choice == 1) {
            data = abi.encodeCall(escrow.accept, (project, M1, payee));
            privileged = sender == client;
        } else if (choice == 2) {
            data = abi.encodeCall(escrow.openDispute, (project, M1, payee, ROOT));
            privileged = sender == client || sender == payee;
        } else if (choice == 3) {
            data = abi.encodeCall(escrow.resolve, (project, M1, payee, award, ROOT));
            privileged = sender == resolver;
        } else if (choice == 4) {
            data = abi.encodeCall(escrow.claim, (project, M1, payee));
        } else {
            data = abi.encodeCall(escrow.applyTimeout, (project, M1, payee));
        }
        vm.prank(sender);
        (bool success,) = address(escrow).call(data);
        if (success && !privileged) ++invalidAuthorization;
        MilestoneEscrow.Tranche memory afterState = escrow.getTranche(project, M1, payee);
        if (
            uint8(beforeState.state) >= uint8(MilestoneEscrow.State.SETTLED)
                && keccak256(abi.encode(beforeState)) != keccak256(abi.encode(afterState))
        ) ++terminalRewrites;
    }

    function donate(uint32 amount) external {
        asset.mint(address(escrow), amount % 100);
    }
}

contract SettlementInvariantTest is SettlementTestBase {
    SettlementHandler handler;
    bytes32 initialTerms;

    function setUp() public override {
        super.setUp();
        ProtocolCodec.Terms memory t = terms(M1, 1);
        fund(t);
        initialTerms = ProtocolCodec.termsLeaf(t);
        handler = new SettlementHandler(escrow, evidence, asset, project, client, resolver, members);
    }

    function targetContracts() public view returns (address[] memory targets) {
        targets = new address[](1);
        targets[0] = address(handler);
    }

    function invariantConservationSolvencyAndFixedPayments() public view {
        conservation();
        uint256 outstanding;
        uint256 paid;
        uint256 refunded;
        uint256[3] memory amounts = [uint256(72_000_000), 63_000_000, 45_000_000];
        for (uint256 i; i < 3; ++i) {
            MilestoneEscrow.Tranche memory t = tranche(members[i]);
            require(t.amount == amounts[i] && t.fallbackPayeeBps == 5000, "ALLOCATION_CHANGED");
            require(t.submissionRoot == 0 || t.submissionRoot == ROOT, "ROOT_CHANGED");
            require(
                t.awardPayee <= t.amount && asset.balanceOf(members[i]) == t.paid, "WRONG_RECIPIENT"
            );
            if (
                t.state == MilestoneEscrow.State.SETTLED
                    || t.state == MilestoneEscrow.State.REFUNDED
            ) {
                require(t.paid + t.refunded == t.amount, "TERMINAL_CONSERVATION");
            } else {
                require(t.paid + t.refunded == 0, "PREMATURE_TRANSFER");
                outstanding += t.amount;
            }
            paid += t.paid;
            refunded += t.refunded;
        }
        require(
            outstanding == escrow.totalOutstanding() && paid == escrow.totalPaid()
                && refunded == escrow.totalRefunded()
        );
        require(asset.balanceOf(client) == refunded && asset.balanceOf(address(0x7777)) == 0);
    }

    function invariantFundedSnapshotRolesAndTerminalStatesNeverChange() public view {
        MilestoneEscrow.Milestone memory m = escrow.getMilestone(project, M1);
        require(
            m.version == 1 && m.termsHash == initialTerms && m.client == client
                && m.resolver == resolver,
            "SNAPSHOT_CHANGED"
        );
        require(
            handler.invalidAuthorization() == 0 && handler.terminalRewrites() == 0,
            "AUTHORIZATION_OR_REPLAY"
        );
    }
}
